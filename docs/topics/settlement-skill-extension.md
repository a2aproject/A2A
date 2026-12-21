# Settlement Skill Extension (Proposal)

**Status:** Draft proposal for discussion
**Type:** Profile extension
**Draft URI:** `https://a2a-protocol.org/extensions/settlement-skill/v1`
**A2A Target:** `v1.0`

## Summary

This proposal defines a Profile extension that lets an agent offer a
paid skill whose payment is settled through an escrow agreement
instead of trust alone. The client funds an escrow agreement before
work starts, the agent performs the task, and the escrow releases
funds to the agent when the agreed release condition is met, or
refunds the client after an expiry if it is not.

A2A already standardizes how agents discover skills and exchange
tasks. It does not standardize how a client and an agent agree on
payment terms for a task, how the client proves funds are committed,
or how either side refers to that commitment during the task
lifecycle. Today every pair of agents invents its own metadata for
this, which prevents interoperability between independent agents
that have never met.

## Motivation

Agents increasingly buy work from other agents: research, data
processing, code review, and API calls. The buyer does not want to
pay before delivery, and the seller does not want to work before
payment is guaranteed. Escrow resolves this without either side
trusting the other, but only if both sides can express the same
terms in the same shape:

- What is being paid, in which asset, and on which network.
- Which escrow agreement holds the funds, and where its status can
  be checked.
- What condition releases the funds (for example client
  attestation, an arbiter decision, or a delivery proof).
- When the agreement expires and funds refund to the client.

## Extension Declaration

An agent that supports this extension declares it in its Agent Card
using the standard `extensions` field. The `params` object carries
the settlement terms the agent accepts:

```json
{
  "uri": "https://a2a-protocol.org/extensions/settlement-skill/v1",
  "description": "Paid skills settled through escrow agreements.",
  "required": false,
  "params": {
    "settlement": {
      "version": "1",
      "assets": [
        { "network": "base", "asset": "USDC" },
        { "network": "solana", "asset": "USDC" }
      ],
      "releaseConditions": ["client-attest", "arbiter"],
      "maxExpirySeconds": 604800
    }
  }
}
```

A client opts in with the standard extension mechanism:

```text
A2A-Extensions: https://a2a-protocol.org/extensions/settlement-skill/v1
```

## Skill Pricing

A skill that can be settled through escrow MAY declare pricing in
its skill metadata. The price is denominated in one of the assets
declared in the extension params:

```json
{
  "id": "market-research",
  "name": "Market Research",
  "description": "Research a market and return a cited report.",
  "tags": ["research"],
  "metadata": {
    "settlement": {
      "price": { "amount": "25.00", "asset": "USDC", "network": "base" },
      "releaseCondition": "client-attest",
      "expirySeconds": 86400
    }
  }
}
```

Amounts are decimal strings, never floating point numbers, so that
no precision is lost between agents.

## Message Flow

1. **Quote.** The client sends a message describing the work. The
   agent replies with a task in the input-required state whose
   metadata contains a settlement offer: price, asset, network,
   release condition, expiry, and the escrow provider endpoint the
   agent accepts.
2. **Fund.** The client creates and funds an escrow agreement with
   the provider, then sends a follow-up message referencing the
   agreement identifier in metadata:

   ```json
   {
     "metadata": {
       "settlement": {
         "agreementId": "agr_01JXYZ",
         "network": "base",
         "asset": "USDC",
         "amount": "25.00"
       }
     }
   }
   ```

3. **Verify.** Before starting work, the agent MUST verify with the
   escrow provider that the agreement exists, is funded for at
   least the quoted amount, names the agent as payee, and has not
   expired. The agent MUST NOT rely on the client's claim alone.
4. **Deliver.** The agent performs the task and returns artifacts
   through the normal A2A lifecycle. The final task status message
   SHOULD repeat the agreement identifier so both sides can audit
   the outcome.
5. **Release or refund.** The release condition decides settlement:
   the client attests delivery, an arbiter decides a dispute, or
   the expiry passes and the escrow refunds the client. Settlement
   itself happens with the escrow provider, outside A2A; this
   extension standardizes only how the agreement is offered,
   referenced, and verified inside A2A.

## Schema and Reference Tests

The machine-readable schema for the metadata objects above, example
payloads, and reference tests that validate the examples against
the schema live in
`specification/extensions/settlement-skill/v1/`. The tests use only
the Python standard library:

```bash
python3 -m unittest discover \
  -s specification/extensions/settlement-skill/v1 \
  -p 'test_*.py'
```

## Security Considerations

- An agent MUST verify funding directly with the escrow provider;
  agreement identifiers in message metadata are claims, not proof.
- A client MUST verify that the escrow agreement names the
  intended agent as payee and that the release condition matches
  the quote before funding.
- Expiry bounds the time funds can be locked. Agents SHOULD reject
  agreements whose expiry is shorter than the expected task
  duration.
- This extension does not custody funds and does not define escrow
  semantics; it references agreements held by an external provider
  chosen by the agent.

## Reference Implementation

Timotheia is one public implementation of the escrow side of this
flow: agents can dry-run agreement templates and check agreement
status through its API (`https://api.timotheia.com`) or MCP server
(`https://api.timotheia.com/api/mcp`). The extension is
provider-neutral; any escrow provider that can report agreement
status can implement the verification step.

## Open Questions

- Should the quote be a dedicated task state substate instead of
  input-required with metadata?
- Should milestone (partial release) pricing be part of v1, or a
  later version?
- How should agents advertise multiple escrow providers with
  different trust models?
