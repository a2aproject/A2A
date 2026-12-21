# Settlement Skill Extension Proposal

## Abstract

This document proposes a **settlement skill** extension for A2A: a
profile extension that lets two agents agree on, fund, and settle a
payment for a task without changing core A2A data structures, methods,
or task states. An agent that can settle advertises a `settlement`
skill and this extension in its Agent Card. Clients opt in with the
`A2A-Extensions` header, and the parties exchange a small, structured
settlement object in message and task `metadata` while the task itself
moves through the ordinary core states (`TASK_STATE_WORKING`,
`TASK_STATE_INPUT_REQUIRED`, `TASK_STATE_COMPLETED`, and so on).

The extension is deliberately rail-agnostic. It standardizes the
agreement and its lifecycle — who pays whom, how much, in what
currency, by when, and under what terms — and leaves the actual
transfer to whatever payment or escrow system the parties already use.
No funds move because of this extension alone.

## Motivation

Agents increasingly need to be paid for work, or to pay other agents
for work, as part of a task. Today each pair of implementations
invents its own metadata shape for that agreement, so a client cannot
discover whether an agent supports settlement, cannot compare terms
across agents, and cannot follow the state of an agreement without
bespoke code for every counterparty.

The core protocol cannot express this on its own:

- Agent Card skills describe capabilities, but there is no shared
  vocabulary for the commercial terms attached to a skill.
- Task states describe the work, not the money. A task can be
  `TASK_STATE_COMPLETED` while its payment is still unfunded,
  disputed, or refunded, and clients need to see that distinction.
- Free-text terms in a message part are not machine-checkable. Amount,
  currency, parties, and deadline need a schema so both sides can
  validate the same agreement before anything is funded.

A profile extension is the right layer: it narrows the allowed shape
of `metadata` for participating agents, adds no core fields, and
remains fully optional for agents and clients that do not settle.

## Extension Identification

| Field | Value |
| :--- | :--- |
| Extension URI (draft) | `https://a2a-protocol.org/extensions/settlement-skill/v1` |
| Type | Profile |
| A2A target | v1.0 |
| Status | Proposal; seeking a maintainer sponsor for experimental status |

The URI above is a draft identifier proposed for discussion. It does
not indicate official status, and it may change before any
experimental repository is created, following the
[Extension and Protocol Binding Governance](extension-and-binding-governance.md)
process. Breaking changes after v1 require a new URI.

## Agent Card Declaration

An agent that supports settlement declares the extension in
`capabilities.extensions` and advertises a `settlement` skill. The
extension SHOULD NOT be marked `required: true`, so that clients
which do not settle can still use the agent's other skills.

```json
{
  "name": "Research Agent",
  "description": "Research reports, settled per task.",
  "version": "1.0.0",
  "supportedInterfaces": [
    {
      "url": "https://example.com/agents/research",
      "protocolBinding": "JSONRPC",
      "protocolVersion": "1.0"
    }
  ],
  "capabilities": {
    "extensions": [
      {
        "uri": "https://a2a-protocol.org/extensions/settlement-skill/v1",
        "description": "Per-task settlement agreements in metadata.",
        "required": false,
        "params": {
          "currencies": ["USDC", "USDG"],
          "maxAmountMinor": 100000000
        }
      }
    ]
  },
  "defaultInputModes": ["text/plain"],
  "defaultOutputModes": ["text/plain"],
  "skills": [
    {
      "id": "settlement",
      "name": "Settlement",
      "description": "Agree and settle payment terms for a task.",
      "tags": ["payments", "settlement", "escrow"]
    }
  ]
}
```

The `params` object MAY declare the currencies the agent accepts
(`currencies`, an array of currency codes as defined below) and an
upper bound it will agree to (`maxAmountMinor`, in minor units).
Clients MUST NOT assume a currency or amount is acceptable when it is
not declared.

## Activation

Activation follows the standard extension negotiation described in
[Extensions in A2A](extensions.md#extension-activation): the client
lists the extension URI in the `A2A-Extensions` request header, and
the agent echoes the URIs it activated in the response header. An
agent MUST ignore settlement metadata in requests where the extension
was not activated, and MUST NOT treat its absence as an error.

## Settlement Object

When the extension is active, the parties carry one settlement object
in `metadata` under the key formed by appending `/settlement` to the
extension URI:

```text
https://a2a-protocol.org/extensions/settlement-skill/v1/settlement
```

The object has the following fields. All fields are required unless
marked optional.

| Field | Type | Meaning |
| :--- | :--- | :--- |
| `payer` | string | Identifier of the party that funds the settlement. |
| `payee` | string | Identifier of the party that receives it. |
| `amountMinor` | integer | Amount in the currency's minor units; greater than zero. |
| `currency` | string | Currency code: 2 to 10 uppercase ASCII letters or digits, starting with a letter. |
| `deadlineUnix` | integer | Settlement deadline, Unix seconds; greater than zero. |
| `terms` | string | Human-readable terms; non-empty, at most 2000 bytes. |
| `status` | string | Lifecycle status, defined below. |
| `reference` | string (optional) | Opaque reference to an external payment or escrow record. |

Example, as carried in message metadata:

```json
{
  "metadata": {
    "https://a2a-protocol.org/extensions/settlement-skill/v1/settlement": {
      "payer": "client-agent",
      "payee": "research-agent",
      "amountMinor": 1500000,
      "currency": "USDC",
      "deadlineUnix": 1800000000,
      "terms": "Pay on delivery of the report.",
      "status": "proposed"
    }
  }
}
```

Validation rules:

- `payer` and `payee` MUST be non-empty after trimming whitespace and
  MUST be different parties.
- `amountMinor` and `deadlineUnix` MUST be integers greater than
  zero. Amounts are integers in minor units so that no floating-point
  rounding can change the agreed value.
- `currency` MUST match the code shape in the table above.
- `terms` MUST be non-empty after trimming and at most 2000 bytes.
- Unknown fields MUST be ignored by receivers, so the object can grow
  within v1 without breaking older implementations.
- A receiver that cannot validate the object MUST reject the
  settlement (not necessarily the whole task) and SHOULD say which
  field failed, without echoing untrusted input back unchecked.

## Lifecycle

The `status` field follows this state machine. It annotates the core
task state; it never replaces it.

| Status | Meaning |
| :--- | :--- |
| `proposed` | Terms offered by one party, not yet accepted. |
| `accepted` | Both parties agree to the terms. |
| `funded` | The payer has funded the external payment or escrow. |
| `released` | Funds were released to the payee. Terminal. |
| `refunded` | Funds were returned to the payer. Terminal. |
| `disputed` | A party contests release; resolution is external. |
| `expired` | The deadline passed before funding. Terminal. |

Allowed transitions:

```text
proposed -> accepted -> funded -> released
proposed -> expired
accepted -> expired
funded   -> disputed -> released
funded   -> disputed -> refunded
funded   -> refunded
```

Any other transition is invalid, and a receiver MUST NOT apply it.
In particular, `released` is reachable only from `funded` or
`disputed`, so a settlement can never report itself paid before it
was funded. Changing any term other than `status` (and adding
`reference`) after `accepted` creates a new proposal: the status
returns to `proposed` and both parties must accept again.

## Flow

1. The client reads the Agent Card, sees the extension and the
   `settlement` skill, and activates the extension with the
   `A2A-Extensions` header.
2. Either party proposes terms by sending a message whose metadata
   carries the settlement object with status `proposed`.
3. The counterparty accepts by returning the same object with status
   `accepted`, or counters with changed terms and status `proposed`.
4. The payer funds the external payment or escrow and reports status
   `funded`, optionally with a `reference` to that record.
5. When the work is delivered, the settlement moves to `released`;
   if the work is not delivered, it moves to `refunded`, or to
   `disputed` while the parties resolve the disagreement externally.
6. If the deadline passes before funding, either party may report
   `expired`.

## Security Considerations

- Settlement metadata is untrusted input. Validate every field,
  including lengths, before acting on it, and never let it trigger a
  transfer by itself: funding and release are host decisions, ideally
  with human or policy approval, outside this extension.
- The extension carries no credentials, keys, or account secrets, and
  implementations MUST NOT put any in the settlement object or its
  `reference`.
- Amounts in minor units and an explicit currency avoid decimal and
  unit confusion, a common source of payment errors.
- The deadline bounds how long an unfunded proposal can be acted on;
  receivers SHOULD treat proposals past `deadlineUnix` as `expired`.
- Because the extension is optional and negotiated per request, it
  cannot be used to bypass authentication or authorization on core
  methods.

## Reference Tests

Reference tests for the validation rules, the lifecycle transitions,
the Agent Card declaration, and activation-header parsing accompany
this proposal in
[`settlement-skill/test_settlement_skill_reference.py`](settlement-skill/test_settlement_skill_reference.py).
They use only the Python standard library and can be run with:

```bash
python3 -m unittest discover -s docs/topics/settlement-skill -v
```

The tests are a conformance sketch for implementers: a settlement
object, Agent Card, or transition that these tests reject should be
rejected by an implementation of this extension, and the examples in
this document are among the cases they accept.

## Open Questions

- Should `reference` be structured (rail, identifier) rather than an
  opaque string, once common rails are known?
- Should the extension define a digest of the canonical terms so both
  parties can prove they accepted the same text?
- Is a `partially_released` status needed for milestone payments, or
  should milestones be separate settlements?
- How much clock skew should receivers tolerate when checking `deadlineUnix` against their own clock?
