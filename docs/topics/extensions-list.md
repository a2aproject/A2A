# A2A Extensions List

This page lists Agent2Agent (A2A) extensions and custom protocol bindings across four categories: the two [`a2aproject`](https://github.com/a2aproject) governance tiers (**Official** and **Experimental**), plus **Example** and **Independent** entries.

Anyone can define and publish an A2A extension or custom protocol binding under their own domain and URI. Only **Official** and **Experimental** entries are governed under the `a2aproject` GitHub organization per the [Extension and Protocol Binding Governance](extension-and-binding-governance.md) framework.

*Last verified: 2026-12-04.*

## Categories and Readiness

Each entry is organized by **Category** (hosting and governance) and described using fixed fields: **Type** (for extensions), **A2A Target**, and **Readiness** (observed public artifacts).

| Category | Hosting & Governance | What It Means |
| :--- | :--- | :--- |
| **Official** *(governed tier)* | `a2aproject` (`ext-*`, `cpb-*`) | Approved and recommended by the Technical Steering Committee (TSC). Requires an RFC 2119 specification, Apache 2.0 license, `MAINTAINERS.md`, and at least one reference implementation (production-quality required for graduation). |
| **Experimental** *(governed tier)* | `a2aproject` (`experimental-ext-*`, `experimental-cpb-*`) | Incubating under an A2A Maintainer sponsor. Not TSC-recommended; breaking changes are expected, and URIs may change before graduation. |
| **Example** | `a2aproject/a2a-samples` | Illustrative samples that show how to implement extensions. Not governed specifications. |
| **Independent** | External organization or community | Defined, hosted, and governed outside `a2aproject` under the author's own domain and URI. Listed for discoverability only; `a2aproject` does not endorse, audit, or maintain them. |

The tables below use three fixed vocabularies:

- **Type**: Applies to extensions only (custom protocol binding tables omit this column). Matches the categories in [Scope of Extensions](extensions.md#scope-of-extensions)—`Data-only` (Agent Card metadata that does not change request-response behavior), `Profile` (request-response message schemas, metadata, or metadata-annotated task states), `Method` (new RPC methods), or `State Machine` (new task states or transitions)—plus `TBD` when no specification has been published yet. Entries that combine or span multiple categories separate them with `/`.
- **A2A Target**: The core A2A version declared or evidenced by the specification, SDK, or proposal: `v0.3`, `v1.0`, `v0.3 / v1.0` (confirmed dual-version support, with the split noted in Summary), `mixed (draft)` (draft spec that mixes v0.3 and v1.0 conventions without declaring one version), or `v1.1 draft`. As a rough guide, v1.0 uses the `A2A-Extensions` header and `TASK_STATE_*` enum values while v0.3 uses `X-A2A-Extensions` and lowercase states.
- **Readiness**: Observed public artifacts across the project's public repositories (the linked repository or companion SDK and conformance repositories). Labels identify which artifact sets exist rather than a single linear ranking; each entry uses the single mutually exclusive label below that matches its artifacts (`SDK` refers to a reusable client or server library, as distinct from a runnable sample or reference application):
    - `Repo initialized` — repository created; no specification draft published yet.
    - `Draft spec` — specification draft published (in the repository or an open PR); no reference implementation, SDK, or conformance suite yet.
    - `Spec + ref impl` — specification plus sample or reference implementation, without a reusable SDK or conformance suite.
    - `Spec + SDK` — specification (or normative SDK reference documentation, where noted in Summary) plus one or more reusable SDKs, without an automated conformance suite.
    - `Spec + conformance` — specification plus an automated conformance test suite (with or without a reference implementation), without a reusable SDK.
    - `Spec + SDK + conformance` — specification, reusable SDK(s), and an automated conformance test suite.

!!! note "URI Resolution"
    Per [URI namespaces](extension-and-binding-governance.md#uri-namespaces), extension and binding URIs are unique identifiers. They do not need to resolve over HTTP.

## Official Extensions

Official extensions use the `ext-*` repository prefix under `a2aproject` and the `https://a2a-protocol.org/extensions/` URI prefix.

*No extensions have graduated to Official status yet.*

See [Graduation to Official Status](extension-and-binding-governance.md#graduation-to-official-status) for the promotion process. Once an extension graduates, its repository is renamed from `experimental-ext-*` to `ext-*`, and its listing moves to this section alongside any documentation added on the A2A website per the Acceptance step.

## Experimental Extensions

Experimental extensions incubate under `a2aproject` with the `experimental-ext-*` repository prefix and sponsorship from an A2A Maintainer. They are not officially recommended by the TSC; breaking changes are expected, and URIs may change before graduation. Entries are ordered alphabetically.

| Extension | Type | A2A Target | Readiness | Summary | References & Draft URI |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **CRATB-Auth** ([`experimental-ext-cratb-auth`](https://github.com/a2aproject/experimental-ext-cratb-auth)) | Profile | `v1.0` | Spec + SDK + conformance | Claim Rich Agent Task Bound Authentication using OID4VP and SD-JWT credentials for single-hop and multi-hop identity verification. Apache 2.0; Python SDK and conformance tests available. | [v0.1 spec](https://github.com/a2aproject/experimental-ext-cratb-auth/blob/main/spec/v0.1/extension.md) · [Proposal #2355](https://github.com/a2aproject/A2A/issues/2355) · draft URI: `https://github.com/a2aproject/experimental-ext-cratb-auth/tree/main/v1` |
| **Live Audio** ([`experimental-ext-live-audio`](https://github.com/a2aproject/experimental-ext-live-audio)) | TBD | `v1.1 draft` | Repo initialized | Shared live-audio conventions over `SendLiveMessage` (format negotiation, turn handling, interruption, and playback reporting). Repository initialized; specification draft pending. | [Proposal #2441](https://github.com/a2aproject/A2A/issues/2441) *(no URI yet)* |
| **Media Type Schemas** ([`experimental-ext-media-type-schemas`](https://github.com/a2aproject/experimental-ext-media-type-schemas)) | Data-only | `v1.0` | Draft spec | Advertises structured media-type schemas and per-skill canonical input modes on the Agent Card. Apache 2.0; no reference implementation yet. | [v1 spec](https://github.com/a2aproject/experimental-ext-media-type-schemas/blob/main/v1/spec.md) · [Proposal #2396](https://github.com/a2aproject/A2A/issues/2396) · draft URI: `https://a2a-protocol.org/extensions/media-type-schemas/v1` |
| **OID4VP In-Task Authorization** ([`experimental-ext-oid4vp-auth`](https://github.com/a2aproject/experimental-ext-oid4vp-auth)) | Profile | `v1.0` | Spec + ref impl | Uses OpenID for Verifiable Presentations (OID4VP) for just-in-time authorization during `TASK_STATE_AUTH_REQUIRED`. Apache 2.0; TypeScript sample available. | [v1 spec](https://github.com/a2aproject/experimental-ext-oid4vp-auth/blob/main/v1/spec.md) · [Proposal #1463](https://github.com/a2aproject/A2A/issues/1463) · draft URI: `https://github.com/a2aproject/experimental-ext-oid4vp-auth/tree/main/v1` |
| **Structured Input** ([`experimental-ext-structured-input`](https://github.com/a2aproject/experimental-ext-structured-input)) | Profile | `mixed (draft)` | Draft spec | Requests schema-validated JSON input during input-required task states with validation feedback loops. Apache 2.0; spec mixes v1.0 `A2A-Extensions` with v0.3 lowercase `input-required` state names. | [v1 spec](https://github.com/a2aproject/experimental-ext-structured-input/blob/main/v1/spec.md) *(no proposal issue)* · draft URI: `https://github.com/a2aproject/experimental-ext-structured-input/tree/main/v1` |

### Companion Extension Drafts in `experimental-cpb-slimrpc`

The [`experimental-cpb-slimrpc`](https://github.com/a2aproject/experimental-cpb-slimrpc) binding repository also hosts three companion extension drafts in `spec/v1/` (not standalone `experimental-ext-*` repositories). All three drafts currently declare URIs under `a2a-protocol.org` prefixes reserved for Official artifacts (two under `/extensions/` and one under `/bindings/`). Those URIs are **draft identifiers**—they do **not** indicate Official status and may change before graduation. Entries are ordered alphabetically.

| Extension | Type | A2A Target | Readiness | Summary | References & Draft URI |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A2A Collaborative Task** | Profile | `v1.0` | Draft spec | Connects multiple A2A agent tasks through a relay so each peer's output becomes input to other peers; builds on Shared Task. Apache 2.0. | [v1 spec](https://github.com/a2aproject/experimental-ext-collaborative-task/blob/main/spec/v1/a2a-collaborative-task.md) · draft URI: `https://a2a-protocol.org/extensions/collaborative-task/v1` |
| **A2A Shared Task** | Profile | `v1.0` | Draft spec | Defines `message-sender` metadata in `Message.metadata` so an agent can identify which client sent each message to a shared running task. Apache 2.0. | [v1 spec](https://github.com/a2aproject/experimental-ext-collaborative-task/blob/main/spec/v1/a2a-shared-task.md) · draft URI: `https://a2a-protocol.org/extensions/shared-task/v1` |
| **SLIMRPC Collaborative Task** | Profile | `v1.0` | Draft spec | Implements A2A Collaborative Task over SLIMRPC group channels with capability-based transport mode negotiation. Apache 2.0. | [v1 spec](https://github.com/a2aproject/experimental-cpb-slimrpc/blob/main/spec/v1/slimrpc-collaborative-task.md) · draft URI: `https://a2a-protocol.org/bindings/experimental-slimrpc/extensions/collaborative-task/v1` |

!!! note "Experimental Status and Draft URIs"
    Experimental extension and custom protocol binding repositories may not yet meet all [Official requirements](extension-and-binding-governance.md#official) and [graduation criteria](extension-and-binding-governance.md#graduation-to-official-status) (such as RFC 2119 conformance language, `MAINTAINERS.md`, and a production-quality reference implementation). Any `a2a-protocol.org` URI declared inside an experimental draft (for example, Media Type Schemas, SLIMRPC, WebSocket, or the companion drafts above) is a **draft identifier**—it does **not** indicate Official status and may change before graduation.

## Example Extensions

Illustrative sample extensions live in [`a2aproject/a2a-samples`](https://github.com/a2aproject/a2a-samples) under the Apache 2.0 license. They demonstrate how extensions work in code and are not governed `ext-*` specifications. Each sample is versioned independently (for example, `v1`) while targeting A2A `v0.3`. See also [List of Example Extensions](extensions.md#list-of-example-extensions). Entries are ordered alphabetically.

| Extension | Type | A2A Target | Readiness | Summary |
| :--- | :--- | :--- | :--- | :--- |
| **[Agent Gateway Protocol (AGP)](https://github.com/a2aproject/a2a-samples/tree/main/extensions/agp)** | Profile | `v0.3` | Spec + ref impl | Introduces Autonomous Squads and capability-based intent routing over A2A (v1 sample; Python prototype). |
| **[Secure Passport](https://github.com/a2aproject/a2a-samples/tree/main/extensions/secure-passport)** | Profile | `v0.3` | Spec + ref impl | Passes contextual caller identity and signed state in `Message` metadata (v1 sample; Python prototype using mock signatures). |
| **[Timestamp](https://github.com/a2aproject/a2a-samples/tree/main/extensions/timestamp)** | Profile | `v0.3` | Spec + ref impl | Minimal "Hello World" extension adding UTC timestamps to `Message` and `Artifact` metadata (v1 sample; Python, Go, and JS reference implementations). |
| **[Traceability](https://github.com/a2aproject/a2a-samples/tree/main/extensions/traceability)** | Profile | `v0.3` | Spec + ref impl | Attaches `ResponseTrace` metadata to `Message` and `Artifact` objects (v1 sample; Python reference implementation). |

## Independent Extensions

!!! info "Externally Governed"
    Independent extensions are defined, hosted, and maintained outside `a2aproject` under their authors' own URIs. Listing an extension here helps developers discover real-world work and does **not** imply TSC endorsement, security review, or maintenance by `a2aproject`.

To be listed here, an independent extension must declare one or more explicit A2A extension URIs (or a versioned URI pattern) via `capabilities.extensions`, publish a public specification or normative extension documentation under an open-source or open-content license (including public-domain dedications such as CC0), and provide a public reference implementation, SDK, or conformance suite. Standalone protocols that integrate with A2A without declaring an A2A extension URI are outside this list. Entries are ordered alphabetically.

| Extension | Type | A2A Target | Readiness | Summary | References & URI |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A202 Commercial Extension** ([`a202-protocol/a202`](https://github.com/a202-protocol/a202)) | Profile | `v1.0` | Spec + conformance | Horizontal layer for B2B commercial transactions carrying signed authority and negotiation objects over A2A without changing core A2A task states. Apache 2.0; includes reference examples and conformance suite. | [v0.1 A2A spec](https://github.com/a202-protocol/a202/blob/main/bindings/a2a-binding-v0.1.md) · [Issue #2143](https://github.com/a2aproject/A2A/issues/2143) · `https://schemas.a202.org/a2a-ext/commercial/0.1` |
| **A2A x402 Payments Extension** ([`google-agentic-commerce/a2a-x402`](https://github.com/google-agentic-commerce/a2a-x402)) | Profile | `v0.3` | Spec + SDK | Adds HTTP 402 and cryptocurrency payment requirements, verification, and settlement flows using `x402.payment.*` metadata on core A2A task states. Apache 2.0; Python SDK (`x402-a2a`) available. | [v0.2 spec](https://github.com/google-agentic-commerce/a2a-x402/blob/main/spec/v0.2/spec.md) · `https://github.com/google-agentic-commerce/a2a-x402/blob/main/spec/v0.2` |
| **A2UI A2A Extension** ([`a2ui-project/a2ui`](https://github.com/a2ui-project/a2ui)) | Profile | `v0.3 / v1.0` | Spec + SDK + conformance | Sends declarative, framework-agnostic UI payloads (`application/a2ui+json`) for native client rendering. Apache 2.0; Python SDK supports A2A v0.3–1.x and conformance suite is included (A2UI v1.0 spec examples still use `X-A2A-Extensions`). | [v1.0 spec](https://a2ui.org/specification/v1.0-a2ui-extension-specification/) · `https://a2ui.org/a2a-extension/a2ui/v1.0` |
| **Agent Payments Protocol (AP2)** ([`google-agentic-commerce/AP2`](https://github.com/google-agentic-commerce/AP2)) | Profile | `v0.3` | Spec + ref impl | Verifiable Intent, Cart, and Payment Mandates carried as structured data parts for agent-led commerce. Core spec is transport-agnostic; the A2A extension URI is defined in the Apache 2.0 repository's A2A v0.3 reference samples (Python, Go, Android). | [spec](https://github.com/google-agentic-commerce/AP2/blob/main/docs/ap2/specification.md) · `https://github.com/google-agentic-commerce/ap2/v1` |
| **Agent Stack (BeeAI) Extensions** ([`i-am-bee/agentstack`](https://github.com/i-am-bee/agentstack)) | Profile / Data-only | `v0.3` | Spec + SDK | Suite of platform extensions spanning Agent Card metadata and request-response profiles for UI (trajectory, citations, forms), service injection (LLM, MCP, embeddings), auth, and approvals. Apache 2.0; normative SDK reference docs with Python and TypeScript SDKs. | [docs](https://agentstack.beeai.dev/stable/agent-integration/overview) · e.g. `https://a2a-extensions.agentstack.beeai.dev/ui/trajectory/v1` (URI prefix `https://a2a-extensions.agentstack.beeai.dev/`) |
| **PharmA2A** ([`pharma2a/pharma2a`](https://github.com/pharma2a/pharma2a)) | Profile | `v1.0` | Spec + ref impl | Sector profile for pharmacy-to-supplier ordering: five JSON Schema messages carried as data parts and artifacts, with no new method or state. Apache 2.0 (code) / CC0 1.0 (schemas); Python reference implementation, CLI, and mail bridge. | [spec](https://github.com/pharma2a/pharma2a/blob/main/SPECIFICATION.md) · [Issue #2447](https://github.com/a2aproject/A2A/issues/2447) · `https://pharma2a.org/ext/v1` |
| **Universal Commerce Protocol (UCP)** ([`Universal-Commerce-Protocol/ucp`](https://github.com/Universal-Commerce-Protocol/ucp)) | Profile | `v0.3` | Spec + SDK + conformance | Multi-vendor commerce checkout extension carried over A2A data parts with JSON Schema validation. Apache 2.0; companion Python and JS SDKs and conformance suite available. | [A2A extension spec](https://ucp.dev/latest/specification/shopping/checkout/a2a/) · e.g. `https://ucp.dev/2026-08-25/specification/reference` (pattern `https://ucp.dev/{ucp_version}/specification/reference`) |
| **Wake Receipt (AgentCoffeeBreak)** ([`AgentCoffeeBreak/agentcoffeebreak-plugin`](https://github.com/AgentCoffeeBreak/agentcoffeebreak-plugin)) | Profile | `v1.0` | Spec + ref impl | Asynchronous wake/wait completion for delegated tasks: when a delegated wait or watch completes, the result carries a signed Wake Receipt — an integrity-protected completion record (result hash + Ed25519 signature, bound to the job identifier) that the delegating party can verify without trusting the transport. The first extension on this list covering wake/wait completion. Live reference implementation is the AgentCoffeeBreak service itself; receipts verify against the public key published in the agent card and the format reference. | [spec](https://agentcoffeebreak.com/formats) · `https://agentcoffeebreak.com/a2a-ext/wake-receipt/v1` |

## Custom Protocol Bindings

[Custom Protocol Bindings](custom-protocol-bindings.md) use the same two-tier governance model (`cpb-*` for Official and `experimental-cpb-*` for Experimental) and the `https://a2a-protocol.org/bindings/` URI prefix once official.

### Official Custom Protocol Bindings

*No custom protocol bindings have graduated to Official status yet.*

Once a custom protocol binding graduates, its repository is renamed from `experimental-cpb-*` to `cpb-*`, and its listing moves to this section alongside any documentation added on the A2A website per the [Acceptance](extension-and-binding-governance.md#graduation-to-official-status) step.

### Experimental Custom Protocol Bindings

Experimental custom protocol bindings incubate under `a2aproject` with the `experimental-cpb-*` repository prefix and sponsorship from an A2A Maintainer. They are not officially recommended by the TSC; breaking changes are expected, and draft URIs under `https://a2a-protocol.org/bindings/` do not indicate Official status and may change before graduation. Entries are ordered alphabetically.

| Binding | A2A Target | Readiness | Summary | References & Draft URI |
| :--- | :--- | :--- | :--- | :--- |
| **SLIMRPC** ([`experimental-cpb-slimrpc`](https://github.com/a2aproject/experimental-cpb-slimrpc)) | `v0.3 / v1.0` | Spec + SDK | Carries A2A Protocol Buffers over AGNTCY SLIM with end-to-end encryption and multicast group channels; also hosts three [companion extension drafts](#companion-extension-drafts-in-experimental-cpb-slimrpc). Apache 2.0; v1 spec targets A2A v1.0 while companion multi-language SDKs (Go, Python, Java, .NET, Node, and Rust) support v0.3 and v1.0. | [v1 spec](https://github.com/a2aproject/experimental-cpb-slimrpc/blob/main/spec/v1/slimrpc.md) · [Proposal #1723](https://github.com/a2aproject/A2A/issues/1723) · draft URI: `https://a2a-protocol.org/bindings/experimental-slimrpc/v1` |
| **WebSocket** ([`experimental-cpb-websocket`](https://github.com/a2aproject/experimental-cpb-websocket)) | `v1.0` | Draft spec | JSON-RPC 2.0 over WebSocket transport binding. Apache 2.0; v1 specification draft is in open PR #1 with no reference implementation yet. | [v1 spec PR #1](https://github.com/a2aproject/experimental-cpb-websocket/pull/1) · [Proposal #1864](https://github.com/a2aproject/A2A/issues/1864) · draft URI: `https://a2a-protocol.org/bindings/experimental-websocket/v1` |

### Independent Custom Protocol Bindings

*No independent custom protocol bindings are listed yet.*

Independent custom protocol bindings may be listed here if they declare a binding URI via `supportedInterfaces[].protocolBinding`, publish a public specification or normative binding documentation under an open-source or open-content license (including public-domain dedications such as CC0), and provide a public reference implementation, SDK, or conformance suite. Listing is for discoverability only and does **not** imply TSC endorsement, security review, or maintenance by `a2aproject`.

## Proposing or Updating an Entry

- **Propose a new `a2aproject` extension or binding**: Follow the [Proposal Phase](extension-and-binding-governance.md#proposal-phase) by opening an issue in `a2aproject/A2A`. Browse active proposals with the [`extension-proposal` label](https://github.com/a2aproject/A2A/labels/extension-proposal).
- **Graduate an experimental repository**: Open a [Graduation Proposal](extension-and-binding-governance.md#graduation-to-official-status) issue in `a2aproject/A2A` for a TSC vote.
- **Update governed entries**: Open a pull request updating `docs/topics/extensions-list.md` when an `a2aproject` extension or binding repository is created, promoted to Official status, or archived (to remove it from active tables), or when an entry's A2A target or readiness changes (for example, a spec draft, SDK, or conformance suite lands).
- **Add, update, or remove an Independent entry**: Open a pull request against `docs/topics/extensions-list.md`. Pull requests for Independent entries are reviewed through the repository's standard pull-request review process (per `CODEOWNERS`) against the listing criteria above. Independent entries may be removed if they no longer meet those criteria (for example, if a repository is archived or deleted, its license changes to non-open-source, or its specification link becomes unavailable).
