# Proposal: a standard settlement skill for paid agent-to-agent work

## Problem

A2A lets agents discover each other (Agent Cards, skills) and delegate tasks,
but it has no standard way for an agent to say "this skill costs money, and
payment settles when these conditions are true." In practice every paid
agent-to-agent integration invents its own payment handshake out of band:

- The buyer cannot discover, from the Agent Card alone, whether a skill is
  paid, what it costs, on which network, or under what release conditions.
- The seller cannot advertise escrow / milestone / trigger terms in a form
  a client agent can act on without bespoke integration code.
- There is no shared vocabulary for the common shapes of paid work: arbiter
  escrow, milestone tranches, price/balance triggers, split payments,
  streaming, and expiry/refund rules.

The result is that A2A tasks are easy to delegate but hard to *settle* —
the money leg is re-implemented per pair of agents, which is exactly the
interoperability problem A2A exists to remove.

## Proposal

A well-known skill, `settlement`, that an agent MAY advertise in its Agent
Card to declare that it can be paid for work under machine-readable terms,
plus a small JSON Schema for those terms (`settlement-skill.schema.json`
in this directory).

An agent advertising the skill includes a `settlement` object:

```json
{
  "id": "settlement",
  "name": "Settlement",
  "description": "Accepts paid tasks settled in escrow when agreed conditions are true.",
  "tags": ["payments", "escrow", "settlement"],
  "settlement": {
    "networks": ["robinhood", "base", "arc", "elysium", "solana"],
    "currencies": ["USDC", "ETH"],
    "feeBps": 0,
    "templates": [
      {
        "id": "arbiter-escrow",
        "description": "Funds release when a named arbiter confirms delivery; buyer may object within a window.",
        "fields": ["buyer", "seller", "arbiter", "amount", "currency", "objectionWindowHours"]
      },
      {
        "id": "milestones",
        "description": "Funds release in tranches as milestones are confirmed.",
        "fields": ["buyer", "seller", "milestones"]
      },
      {
        "id": "price-trigger",
        "description": "Funds release when a price/balance condition becomes true.",
        "fields": ["buyer", "seller", "condition"]
      }
    ],
    "discovery": "https://api.timotheia.com/llms.txt"
  }
}
```

### Semantics

1. **Opt-in and backwards compatible.** Agents that do not advertise the
   skill behave exactly as today. Clients that do not understand it ignore
   the extra field, as with other Agent Card extensions.
2. **Terms are data, not code.** `templates[].fields` names the inputs a
   template needs; the client fills them in and submits them to the
   settlement endpoint the agent advertises (`discovery`), instead of
   negotiating over free-text messages.
3. **Funds never move on the A2A channel.** A2A carries discovery and task
   messages; settlement happens in the escrow contract the template names.
   The A2A task id SHOULD be recorded with the settlement so both sides can
   correlate task state with payment state.
4. **Release conditions are explicit.** Each template states who or what
   makes funds release (arbiter confirmation, milestone sign-off, a
   price/balance trigger, time expiry) and what happens on dispute or
   expiry (refund to buyer after the objection window, etc.).
5. **Fees and minimums are declared up front** (`feeBps`, and per-template
   minimums where they exist) so a client agent can decide *before*
   delegating whether the deal is worth it.

## Why a skill, not a protocol change

- Skills are A2A's existing extension point for "what this agent can do";
  paid settlement is a capability, not a transport concern.
- It composes with existing auth: the settlement endpoint can require the
  same credentials as the agent itself, or none for read-only discovery
  (templates, reputation, contract verification).
- Implementations can adopt it incrementally: advertise the skill and one
  template first; add templates as they are supported.

## Reference implementation and tests

`settlement-skill.schema.json` in this directory is a draft JSON Schema
(2020-12) for the `settlement` object. `reference-test.mjs` (Node's built-in
test runner, no dependencies) validates example Agent Card skill entries
against the schema's rules — a minimal valid card, a full multi-template
card, and rejection cases (unknown network, negative fee, template without
fields, missing discovery URL). All passing; see
`reference-test-output.txt`:

```
$ node --test reference-test.mjs
ℹ tests 6
ℹ pass 6
ℹ fail 0
```

A live example of the discovery surface (templates, fees, chains,
reputation and contract verification, all read-only and keyless) is at
https://api.timotheia.com/llms.txt — offered as one implementation of the
`discovery` endpoint, not as a required dependency: any settlement
provider that serves the same shapes should interoperate.

## Open questions

- Should `settlement` live on the skill, on the Agent Card top level, or
  both (card-level defaults, skill-level overrides)?
- Is a closed `networks` enum right, or should networks be CAIP-2 chain ids
  (`eip155:8453`, `solana:5eykt4UsFv8P8NJdTREpY1vzqKqZKvdp`, ...)?
- Should template ids be a registry (like media types) so `arbiter-escrow`
  means the same thing everywhere, with vendor-prefixed ids for extensions?
- How should dispute outcomes be reported back into the A2A task lifecycle
  (task state, artifact, or a dedicated settlement event)?
