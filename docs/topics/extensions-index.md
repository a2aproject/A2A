# A2A Extensions Index

This page lists the extensions and custom protocol bindings hosted under the [`a2aproject`](https://github.com/a2aproject) GitHub organization. Entries are grouped by their lifecycle tier in the [Extension and Protocol Binding Governance](extension-and-binding-governance.md) framework.

Anyone can define and publish an A2A extension or custom protocol binding independently under their own domain and URI. This index tracks only artifacts governed under `a2aproject`.

## Official Extensions

Official extensions use the `ext-*` repository prefix under `a2aproject` and the `https://a2a-protocol.org/extensions/` URI prefix. Each official extension requires an RFC 2119 specification, an Apache 2.0 license, designated maintainers in `MAINTAINERS.md`, at least one production-quality reference implementation, and a Technical Steering Committee (TSC) vote.

*No extensions have graduated to Official status yet.*

See [Graduation to Official Status](extension-and-binding-governance.md#graduation-to-official-status) for the promotion process. Once an extension graduates, its repository is renamed from `experimental-ext-*` to `ext-*` and added to this section.

## Experimental Extensions

Experimental extensions incubate under `a2aproject` with the `experimental-ext-*` repository prefix and sponsorship from an A2A Maintainer. They are not officially recommended by the TSC, and breaking changes are expected prior to graduation.

| Extension | Repository | Type | Summary | Specification / Proposal |
| :--- | :--- | :--- | :--- | :--- |
| OID4VP In-Task Authorization | [`experimental-ext-oid4vp-auth`](https://github.com/a2aproject/experimental-ext-oid4vp-auth) | Profile / Data-only | Uses OpenID for Verifiable Presentations (OID4VP) for just-in-time authorization during `TASK_STATE_AUTH_REQUIRED`. | [v1 spec](https://github.com/a2aproject/experimental-ext-oid4vp-auth/blob/main/v1/spec.md) · [Proposal #1463](https://github.com/a2aproject/A2A/issues/1463) |
| CRATB-Auth | [`experimental-ext-cratb-auth`](https://github.com/a2aproject/experimental-ext-cratb-auth) | Profile | Claim Rich Agent Task Bound Authentication using OID4VP and SD-JWT credentials for single-hop and multi-hop agent identity verification. | [v0.1 spec](https://github.com/a2aproject/experimental-ext-cratb-auth/blob/main/spec/v0.1/extension.md) · [Proposal #2355](https://github.com/a2aproject/A2A/issues/2355) |
| Structured Input | [`experimental-ext-structured-input`](https://github.com/a2aproject/experimental-ext-structured-input) | Profile | Requests schema-validated JSON input from clients during `input-required` task states with validation feedback loops. | [v1 spec](https://github.com/a2aproject/experimental-ext-structured-input/blob/main/v1/spec.md) |
| Media Type Schemas | [`experimental-ext-media-type-schemas`](https://github.com/a2aproject/experimental-ext-media-type-schemas) | Data-only | Advertises structured media-type schemas and per-skill canonical input modes on the Agent Card. | [v1 spec](https://github.com/a2aproject/experimental-ext-media-type-schemas/blob/main/v1/spec.md) · [Proposal #2396](https://github.com/a2aproject/A2A/issues/2396) |
| Live Audio | [`experimental-ext-live-audio`](https://github.com/a2aproject/experimental-ext-live-audio) | In progress | Shared live-audio conventions over `SendLiveMessage` (format negotiation, turn handling, interruption, and playback reporting). Repository initialized; specification draft in progress. | [Proposal #2441](https://github.com/a2aproject/A2A/issues/2441) |

!!! note "Companion Extensions and Draft URIs"
    The [`experimental-cpb-slimrpc`](https://github.com/a2aproject/experimental-cpb-slimrpc) repository also hosts two experimental extension drafts in its `spec/v1/` directory: [Shared Task](https://github.com/a2aproject/experimental-cpb-slimrpc/blob/main/spec/v1/a2a-shared-task.md) and [Collaborative Task](https://github.com/a2aproject/experimental-cpb-slimrpc/blob/main/spec/v1/a2a-collaborative-task.md).

    Check each experimental repository's specification for its current extension URI. Experimental URIs may change before graduation.

## Custom Protocol Bindings

[Custom Protocol Bindings](custom-protocol-bindings.md) share the same two-tier governance model (`cpb-*` for Official and `experimental-cpb-*` for Experimental) and use the `https://a2a-protocol.org/bindings/` URI prefix once official.

### Official Custom Protocol Bindings

*No custom protocol bindings have graduated to Official status yet.*

### Experimental Custom Protocol Bindings

| Binding | Repository | Summary | Specification / Proposal |
| :--- | :--- | :--- | :--- |
| SLIMRPC | [`experimental-cpb-slimrpc`](https://github.com/a2aproject/experimental-cpb-slimrpc) | Carries A2A Protocol Buffers over SLIMRPC/SLIM with end-to-end encryption and multicast group channels. | [v1 spec](https://github.com/a2aproject/experimental-cpb-slimrpc/blob/main/spec/v1/slimrpc.md) · [Proposal #1723](https://github.com/a2aproject/A2A/issues/1723) |
| WebSocket | [`experimental-cpb-websocket`](https://github.com/a2aproject/experimental-cpb-websocket) | JSON-RPC 2.0 over WebSocket transport binding. | [v1 spec PR #1](https://github.com/a2aproject/experimental-cpb-websocket/pull/1) · [Proposal #1864](https://github.com/a2aproject/A2A/issues/1864) |

## Example and Independent Extensions

- **Example Extensions (`a2a-samples`)**: Illustrative sample extensions in [`a2aproject/a2a-samples`](https://github.com/a2aproject/a2a-samples) demonstrate how extensions work in practice. They are reference samples, not governed `ext-*` specifications. See [List of Example Extensions](extensions.md#list-of-example-extensions).
- **Independent Extensions**: External organizations and community members can define, host, and publish extensions under their own URIs without `a2aproject` hosting. Those extensions are maintained outside this index.

## Proposing or Updating an Entry

- **Propose a new extension or binding**: Follow the [Proposal Phase](extension-and-binding-governance.md#proposal-phase) by opening an issue in `a2aproject/A2A`. Browse active proposals with the [`extension-proposal` label](https://github.com/a2aproject/A2A/issues?q=is%3Aissue+is%3Aopen+label%3Aextension-proposal).
- **Graduate an experimental repository**: Open a [Graduation Proposal](extension-and-binding-governance.md#graduation-to-official-status) issue in `a2aproject/A2A` for a TSC vote.
- **Update this index**: Open a pull request updating `docs/topics/extensions-index.md` when an `a2aproject` extension or custom protocol binding repository is created, promoted to Official status, or archived.
