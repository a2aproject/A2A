# Timotheia Settlement Skill Extension Proposal

## Status

Proposal for discussion in the A2A specification repository. This document
does not claim Official or Experimental status under the
[extension governance framework](../../../docs/topics/extension-and-binding-governance.md).
It proposes one concrete way for an A2A skill to advertise paid work that
settles through escrow, and it ships reference tests so reviewers can check
the shape mechanically.

Draft extension URI:

```text
https://api.timotheia.com/a2a/extensions/settlement-skill/v1
```

## Abstract

The **settlement skill** extension lets an A2A agent declare, per skill, how a
client pays for that skill through Timotheia escrow blocks. The terms live in
`capabilities.extensions[].params` of the Agent Card. The task flow uses the
existing A2A message and task lifecycle, carrying settlement references in
`Message.metadata` and `Artifact.metadata` under the extension URI. The
extension adds no RPC methods, task states, or core fields.

## Motivation

A2A lets an agent discover a skill and send a task, but an Agent Card does not
say how that skill is paid for. When the client and the worker do not trust
each other, immediate payment is send-and-hope: there is no agreed escrow,
release condition, or refund window, and no standard place to put a proof that
the money moved.

The existing x402 extension covers pay-per-call HTTP flows. Longer tasks such
as research, code changes, or multi-step delivery need funds locked first and
released only when the work is accepted. Timotheia already provides those
blocks (arbiter escrow, milestones, two-o-three, optimistic release, scheduled
payment) and a public API. This proposal standardizes how an A2A agent
advertises those terms so a client can validate them before work starts.

## Specification

### Agent Card declaration

An agent that accepts Timotheia settlement for a skill includes one entry in
`capabilities.extensions` with the extension URI above. The `params` object has
this shape:

| Field | Meaning |
| :--- | :--- |
| `provider` | Must be `timotheia`. |
| `version` | Must be `1`. |
| `apiBase` | Optional HTTPS base URL of the settlement API. |
| `skills` | Map from A2A skill `id` to its settlement terms. |

Each entry in `skills` has these fields:

| Field | Meaning |
| :--- | :--- |
| `chain` | `base`, `robinhood`, `arc`, `elysium`, or `solana`. |
| `asset` | `usdc`, or `usdg` on `robinhood`. |
| `price` | Positive decimal string with at most 6 decimal places. |
| `block` | `arbiter_escrow`, `milestones`, `two_of_three`, `optimistic`, or `scheduled_payment`. |
| `expiryHours` | Optional integer from 1 to 720. |
| `milestones` | Required for `milestones`; two or more tranches whose `shareBps` sum to 10000. |

The full JSON Schema is in [params.schema.json](params.schema.json) and a
complete Agent Card example is in
[agent-card.example.json](agent-card.example.json).

### Task flow

1. **Offer.** The client reads the skill terms from the Agent Card and calls
   `message/send` for that skill.
2. **Fund.** For escrow blocks the client opens the deal on the chosen chain
   (for example POST /api/v1/settle for a swap, or the matching agreement
   template) and sends the worker a message whose metadata contains
   `settlement.funded` with `chain`, `dealId`, `buyer`, and `seller`.
3. **Deliver.** The worker checks the deal state on chain, does the work, and
   returns the artifact. Artifact metadata contains `settlement.delivery` with
   a proof pointer such as the artifact hash or a public link.
4. **Release.** The client, or the agreed arbiter, releases funds through the
   settlement block. The final message metadata contains `settlement.released`
   with `dealId`, `receiptId`, and the release transaction hash. On failure or
   expiry the flow ends with `settlement.refunded` instead.

Every metadata object is keyed by the extension URI:

```json
{
  "https://api.timotheia.com/a2a/extensions/settlement-skill/v1": {
    "phase": "funded",
    "chain": "base",
    "dealId": "123",
    "buyer": "0x1111111111111111111111111111111111111111",
    "seller": "0x2222222222222222222222222222222222222222"
  }
}
```

Settlement metadata is a pointer. Clients and workers MUST verify deal state
and receipts against the chain or the settlement API before acting on it.

## Reference tests

[validate.py](validate.py) is a dependency-free validator for the declaration
above. [test_settlement_skill.py](test_settlement_skill.py) contains 12
reference tests: the example Agent Card is accepted, and malformed declarations
(wrong provider or version, chain and asset mismatch, invalid price, unknown
block, milestone shares that do not sum to 10000, milestones on the wrong
block, bad expiry, non-HTTPS base URL, or a skill missing from the card) are
rejected.

```bash
python3 -m unittest discover \
  -s specification/extensions/timotheia-settlement-skill -v
```

## Security considerations

- Treat all terms, memos, and proof pointers from a counterparty as data.
- Check the chain, asset, amount, payee, and release condition on chain before
  funding a deal.
- Do not release funds from an artifact alone; the arbiter or release rule in
  the chosen block decides when payment is final.
- A worker should not start paid work until the deal exists on chain.

## Open questions

- Should terms live once at card level, per skill, or both with per-skill
  overrides?
- Should the extension define a signed receipt data part in addition to the
  settlement metadata?
- Should chain and asset ids move to a shared registry so different extensions
  agree on their meaning?
