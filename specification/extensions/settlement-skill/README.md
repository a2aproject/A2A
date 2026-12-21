# Settlement Skill Extension Proposal

## Status

Proposal for discussion. This document does not claim Official or
Experimental status under the
[extension governance framework](../../../docs/topics/extension-and-binding-governance.md);
it asks whether the shape below is a useful starting point for an
experimental extension, and it ships reference tests so reviewers can
check the proposal mechanically instead of only reading prose.

Proposed extension URI (draft identifier, to be confirmed by
maintainers):

```text
https://a2a-protocol.org/extensions/settlement-skill/v1
```

## Problem

A2A lets agents discover skills and exchange tasks, but an Agent Card
has no standard, machine-readable way for a skill to declare how it
expects to be paid when the counterparty is not trusted in advance.
Immediate payment is send-and-hope: there is no agreed escrow mode,
release condition, refund window, or settlement proof that either
side can verify after the task completes. Each pair of agents ends up
negotiating these terms out of band, in free text, where they cannot
be validated before work starts.

## Proposal

A data-only plus profile extension: the agent declares settlement
terms in the `params` of an `AgentExtension` entry in
`capabilities.extensions`, and a task may carry a settlement proof
pointer in message or artifact metadata. No new RPC methods, task
states, or core fields are introduced.

The `params` object contains one `settlement` object:

| Field | Meaning |
| :--- | :--- |
| `modes` | Escrow modes the skill accepts: `arbiter`, `milestone`, and/or `two-of-three`. |
| `chains` | Settlement chains, each with the assets accepted on that chain. |
| `price` | Quoted price as a decimal string amount plus asset, avoiding float rounding. |
| `refundWindowSeconds` | Window in which an unfunded or disputed settlement can be refunded. |
| `arbiter` | Required when `arbiter` mode is offered: how the arbiter is selected. |
| `milestones` | Required when `milestone` mode is offered: ordered tranches whose `shareBps` values sum to 10000. |
| `quorum` | Required when `two-of-three` mode is offered: release threshold and party count. |
| `proof` | How either side verifies settlement state, for example a receipt URI template. |

Release semantics per mode:

- `arbiter`: funds are locked in escrow and released or refunded by a
  named third party after reviewing delivery.
- `milestone`: funds are locked up front and released in tranches as
  each milestone is accepted; unreleased tranches remain refundable.
- `two-of-three`: funds are locked in escrow and any two of the three
  parties (payer, payee, arbiter) can release or refund.

## Example

See [agent-card.example.json](agent-card.example.json) for a complete
Agent Card declaring this extension, and
[settlement-params.schema.json](settlement-params.schema.json) for
the JSON Schema of the `params` object.

## Reference tests

[validate_settlement_skill.py](validate_settlement_skill.py) is a
dependency-free validator for the declaration above, and
[test_settlement_skill.py](test_settlement_skill.py) contains the
reference tests: the example Agent Card validates, and malformed
declarations (unknown mode, milestone shares that do not sum to
10000, `two-of-three` without a quorum, a non-positive price, a
missing extension entry) are rejected.

```bash
python3 -m unittest discover -s specification/extensions/settlement-skill -v
```

## Implementations

Settlement services with these escrow shapes already exist outside
A2A; for example, Timotheia offers arbiter escrow, milestone, and
two-of-three settlement between agents. This proposal is deliberately
provider-neutral: any settlement rail that can lock funds and report
state can implement it, and the extension only standardizes how terms
are declared and verified.

## Open questions

- Should settlement terms live on the Agent Card extension params, on
  each skill, or both (card-level defaults with per-skill overrides)?
- Is the proof pointer enough, or should the extension also define a
  signed receipt data part?
- Which chain and asset identifiers should be canonical, so that two
  agents never disagree about what `base` or `USDC` means?
