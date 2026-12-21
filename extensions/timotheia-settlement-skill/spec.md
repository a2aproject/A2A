# Timotheia Settlement Skill — A2A Extension Proposal

- **Status:** Draft v0.1 (2026-12-22)
- **Extension URI:** `https://api.timotheia.com/extensions/settlement-skill/v1`
- **A2A Target:** v1.0
- **Type:** Profile
- **Author:** Timotheia (`https://api.timotheia.com`)
- **License:** Specification text CC0 1.0; JSON Schemas and reference test Apache 2.0.

## 1. Abstract

This extension lets two A2A agents agree, in-band, to settle a piece of work
through an escrowed deal: the payer's funds are held in escrow, an arbiter
confirms delivery, and the payer has a veto window before release. It defines
one Agent Card declaration, one skill, two DataPart payloads (an escrow offer
and a settlement confirmation), and a metadata-annotated task substate. It
adds no new RPC method and no new task state. Settlement itself happens
on-chain through Timotheia; A2A carries only the agreement and the receipt.

## 2. Motivation

Core A2A can express "do this task for me", but it cannot express "do this
task for me, and I will pay you from escrow once an arbiter confirms delivery,
with a window for me to object first". Existing payment work (for example the
x402 extension) settles a payment for a response; it does not model escrow,
arbiter confirmation, or a payer veto window, and it does not carry the
chain, asset, and delivery terms a settlement needs. Without a shared shape
for those terms, every agent pair invents its own, and neither side can verify
what the other agreed to. This extension gives those terms one schema, so a
client can check an offer before funding it and an agent can prove, with a
receipt, that a deal was released.

## 3. Conformance

The key words "MUST", "MUST NOT", "REQUIRED", "SHALL", "SHALL NOT",
"SHOULD", "SHOULD NOT", "RECOMMENDED", "MAY", and "OPTIONAL" in this document
are to be interpreted as described in RFC 2119.

## 4. Identification and activation

The extension is identified by the URI
`https://api.timotheia.com/extensions/settlement-skill/v1`. The URI is an
identifier; it is not required to resolve over HTTP.

A client activates the extension by listing the URI in the `A2A-Extensions`
header, as defined in [Extensions](../../docs/topics/extensions.md). An agent that supports the
extension lists the URI in the `A2A-Extensions` response header when the
extension is active for a request.

Agents SHOULD declare the extension with `required: false`. Settlement is
opt-in per task: a client that does not understand the extension simply cannot
use the skill, and the agent MUST still serve ordinary requests from that
client.

This extension has no dependencies on other extensions.

## 5. Agent Card declaration

An agent that offers settlement declares the extension in
`capabilities.extensions` with an `AgentExtension` object:

| Field | Requirement |
| :---- | :---------- |
| `uri` | MUST be `https://api.timotheia.com/extensions/settlement-skill/v1`. |
| `description` | MUST describe how this agent settles (chains, assets, arbiter model). |
| `required` | MUST be present; SHOULD be `false` (see Section 4). |
| `params` | SHOULD be present. Its schema is `schemas/agent-card-extension.json` in this proposal. |

The `params` object carries the settlement configuration:

| Field | Type | Meaning |
| :---- | :--- | :------ |
| `supportedChains` | array of string | Chains the agent settles on. Each value MUST be one of `base`, `robinhood`, `arc`, `elysium`, `solana`. |
| `supportedAssets` | array of string | Assets the agent accepts: `eth`, `usdc`, `usdg`, or a token contract address. |
| `feeBps` | integer | Protocol fee in basis points. Timotheia charges 0%; this MUST be `0` for Timotheia settlement. |
| `arbiterModel` | string | `arbiter` (a named arbiter confirms delivery) or `arbiter-with-veto` (arbiter confirms delivery and the payer has a veto window before release). |

### 5.1 The settlement skill

The agent MUST also expose one skill describing the capability:

| Field | Requirement |
| :---- | :---------- |
| `id` | MUST be `timotheia-settlement`. |
| `name` | MUST be `Timotheia Settlement`. |
| `description` | MUST state that the skill settles work through Timotheia escrow with arbiter confirmation. |
| `tags` | MUST include `settlement` and `escrow`. |
| `inputModes` | MUST include `application/json` (the escrow offer is a DataPart). |
| `outputModes` | MUST include `application/json` (the settlement confirmation is a DataPart). |
| `examples` | SHOULD give one example prompt that produces an escrow offer. |

## 6. DataParts

Settlement terms and receipts travel as `Part` objects with the `data` field
set (DataParts). The containing `Message` MUST list the extension URI in
`Message.extensions`. Every DataPart payload defined here MUST be a JSON
object with a `kind` field discriminating the payload type and an `extension`
field carrying the extension URI.

Amounts are decimal strings (for example `"2"`, `"10.50"`), never JSON
numbers, so that no precision is lost between implementations.

Wallet addresses are public identifiers: an EVM address (`0x` followed by 40
hex characters) or a Solana base58 address (32–44 characters). A private key
or seed phrase MUST NEVER appear in any A2A message, part, or metadata field.

### 6.1 Escrow offer

An escrow offer proposes the terms of one deal. Its normative schema is
`schemas/escrow-offer.json`.

| Field | Type | Requirement |
| :---- | :--- | :---------- |
| `kind` | string | MUST be `escrow-offer`. |
| `extension` | string | MUST be the extension URI. |
| `payer` | string | Wallet address funding the escrow. REQUIRED. |
| `payee` | string | Wallet address receiving the funds on release. REQUIRED. |
| `arbiter` | string | Wallet address of the arbiter that confirms delivery. REQUIRED. |
| `chain` | string | One of `base`, `robinhood`, `arc`, `elysium`, `solana`. REQUIRED. |
| `asset` | string | `eth`, `usdc`, `usdg`, or a token contract address. REQUIRED. |
| `amount` | string | Decimal string, greater than zero. REQUIRED. |
| `delivery` | string | What the payee MUST deliver. REQUIRED, non-empty. |
| `vetoWindowHours` | integer | Hours the payer has to object after delivery is confirmed. Defaults to 24 when absent. MUST be `>= 0`. |
| `settlementEndpoint` | string | Base URI of the settlement API (for example `https://api.timotheia.com`). OPTIONAL. |
| `expiresAt` | string | ISO 8601 timestamp after which the offer is void. OPTIONAL. |

An offer with an `expiresAt` in the past MUST be rejected by the agent. An
agent that cannot settle on the offered chain or asset MUST reject the offer
with a plain-text explanation instead of funding anything.

### 6.2 Settlement confirmation

A settlement confirmation is the receipt for a deal. Its normative schema is
`schemas/settlement-confirmation.json`.

| Field | Type | Requirement |
| :---- | :--- | :---------- |
| `kind` | string | MUST be `settlement-confirmation`. |
| `extension` | string | MUST be the extension URI. |
| `dealId` | string | The settlement system's identifier for the deal. REQUIRED. |
| `chain` | string | One of `base`, `robinhood`, `arc`, `elysium`, `solana`. REQUIRED. |
| `settlementState` | string | One of `escrow-funded`, `delivery-confirmed`, `in-veto-window`, `released`, `objected`, `refunded`. REQUIRED. |
| `arbiterConfirmation` | boolean | Whether the arbiter confirmed delivery. REQUIRED. |
| `releasedAt` | string | ISO 8601 timestamp of release. REQUIRED when `settlementState` is `released`, otherwise OPTIONAL. |
| `txHash` | string | On-chain reference for the funding or release transaction. OPTIONAL. |

## 7. Task-state metadata

Settlement progress is a substate of the core task state machine, carried in
`TaskStatus.message.metadata["timotheia.settlement"]` while the task runs. The
extension adds no new `TaskState` values.

| `TaskStatus.state` | `timotheia.settlement.settlementState` | Meaning |
| :----------------- | :------------------------------------ | :------ |
| `TASK_STATE_WORKING` | `escrow-funded` | Funds are in escrow; the payee is working. |
| `TASK_STATE_WORKING` | `delivery-confirmed` | The arbiter confirmed delivery; the veto window may be open. |
| `TASK_STATE_WORKING` | `in-veto-window` | Delivery confirmed; the payer may still object. |
| `TASK_STATE_WORKING` | `objected` | The payer objected; the arbiter decides the outcome. |
| `TASK_STATE_COMPLETED` | `released` | Funds were released to the payee. The task is done. |
| `TASK_STATE_FAILED` | `refunded` | Funds were returned to the payer. The task failed. |

The metadata value is an object with `settlementState` (REQUIRED, one of the
values above) and `dealId` (REQUIRED once a deal exists). An agent MUST NOT
report `released` unless the release is confirmed on-chain, and MUST NOT
report `refunded` unless the refund is confirmed on-chain.

## 8. Worked example

A client asks a review agent to review a pull request for 2 USDC on Base,
settled through Timotheia escrow with a 24-hour veto window.

**1. The client sends an escrow offer as a DataPart:**

```json
{
  "messageId": "msg-offer-1",
  "role": "ROLE_USER",
  "parts": [
    {
      "data": {
        "kind": "escrow-offer",
        "extension": "https://api.timotheia.com/extensions/settlement-skill/v1",
        "payer": "0x1111111111111111111111111111111111111111",
        "payee": "0x2222222222222222222222222222222222222222",
        "arbiter": "0x3333333333333333333333333333333333333333",
        "chain": "base",
        "asset": "usdc",
        "amount": "2",
        "delivery": "Review pull request #3800 and post findings as a task artifact",
        "vetoWindowHours": 24,
        "settlementEndpoint": "https://api.timotheia.com"
      }
    }
  ],
  "extensions": [
    "https://api.timotheia.com/extensions/settlement-skill/v1"
  ]
}
```

The request carries the header
`A2A-Extensions: https://api.timotheia.com/extensions/settlement-skill/v1`.

**2. The agent accepts the terms**, the payer funds the escrow, and the task
runs with `TaskStatus.state` `TASK_STATE_WORKING` and
`TaskStatus.message.metadata["timotheia.settlement"]` set to
`{"settlementState": "escrow-funded", "dealId": "deal_01J..."}`.

**3. The agent delivers the review.** The arbiter confirms delivery and the
task enters the veto window (`settlementState` `in-veto-window`).

**4. The veto window closes with no objection.** The funds are released and
the agent returns a settlement confirmation as a DataPart:

```json
{
  "kind": "settlement-confirmation",
  "extension": "https://api.timotheia.com/extensions/settlement-skill/v1",
  "dealId": "deal_01J...",
  "chain": "base",
  "settlementState": "released",
  "arbiterConfirmation": true,
  "releasedAt": "2026-12-22T10:00:00Z",
  "txHash": "0xabcd..."
}
```

The task moves to `TASK_STATE_COMPLETED` with the same `released` substate in
its status metadata.

## 9. Security considerations

- Settlement is executed on-chain through the settlement system, not inside
  A2A. A2A messages carry terms and receipts only; a DataPart alone MUST
  NEVER be treated as proof that funds moved.
- Wallet addresses in offers and confirmations are public. Signing of
  settlement requests is the settlement system's concern (Timotheia uses
  EIP-191 personal signatures); no signature material belongs in A2A
  messages.
- An agent MUST verify that an escrow it is asked to work under is actually
  funded before doing the work, and MUST verify on-chain that a release or
  refund happened before reporting `released` or `refunded`.
- The arbiter is a named third party in the offer. A client SHOULD only
  accept an arbiter it trusts; a payee SHOULD check the arbiter address
  before accepting work.

## 10. References

- [A2A Extensions](../../docs/topics/extensions.md) — extension types, activation, and the
  specification requirements this proposal follows.
- [Extension and Protocol Binding Governance](../../docs/topics/extension-and-binding-governance.md)
  — proposal process and the Independent listing this extension targets.
- [A2A Extensions List](../../docs/topics/extensions-list.md) — where this extension is listed
  as an Independent entry.
- Timotheia API reference: `https://api.timotheia.com/llms.txt` and
  `https://api.timotheia.com/skill.md` (settlement endpoints, chains, assets,
  and the signed-request format).
