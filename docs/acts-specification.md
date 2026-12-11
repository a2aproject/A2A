# A2A Conformance Test Specification (ACTS)

**Version:** 0.1.0 (Draft)
**Status:** Proposal
**Target A2A Version:** 1.0

## 1. Introduction

### 1.1. Purpose

The A2A Conformance Test Specification (ACTS) defines a language-neutral, declarative format for specifying conformance tests for implementations of the [Agent2Agent (A2A) Protocol](https://a2a-protocol.org). An ACTS file describes **what** to test and **what to expect**, not **how** to execute the test. Any programming language or framework can implement a test runner that consumes ACTS files.

The goals of this format are:

- **Unify** fragmented conformance testing efforts across the A2A ecosystem.
- **Decouple** test definitions from test infrastructure so that SDK teams can write runners in their own language while testing against one canonical set of tests.
- **Ensure interoperability** by verifying that every conforming SDK produces and consumes wire-level messages that any other conforming SDK can understand.

### 1.2. Scope

ACTS covers **conformance testing** of a single A2A implementation — verifying that a server (or client) correctly implements the protocol as defined in the A2A specification.

ACTS does **not** cover:

- **Interoperability testing** (connecting SDK A's client to SDK B's server). However, ACTS is designed so that if two implementations each pass the full conformance suite, they will interoperate.
- **Performance or load testing.**
- **Application-level behavior** beyond what the protocol requires.

### 1.3. Terminology

The key words "MUST", "MUST NOT", "REQUIRED", "SHALL", "SHALL NOT", "SHOULD", "SHOULD NOT", "RECOMMENDED", "MAY", and "OPTIONAL" in this document are to be interpreted as described in [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119).

- **SUT** — System Under Test. The A2A server implementation being tested.
- **Runner** — A program that reads ACTS files, executes the described tests against a SUT, and reports results.
- **Test** — A single named scenario that verifies one or more protocol requirements.
- **Step** — An individual action within a test (e.g., send a message, check the response).
- **Suite** — A named grouping of related tests.

### 1.4. File Format

ACTS files are expressed in [YAML 1.2](https://yaml.org/spec/1.2.2/). Runners SHOULD also accept equivalent JSON input. All examples in this specification use YAML.

### 1.5. Notational Conventions

Data structures in this specification are defined using [CDDL (Concise Data Definition Language)](https://www.rfc-editor.org/rfc/rfc8610) as extended by [RFC 9165](https://www.rfc-editor.org/rfc/rfc9165). CDDL rules describe the logical structure; the serialization is YAML (or JSON).

In CDDL definitions:

- `text` corresponds to a YAML string.
- `int` corresponds to a YAML integer.
- `bool` corresponds to a YAML boolean.
- `any` corresponds to any YAML value.
- `? key` denotes an optional field.
- `* key` denotes zero or more entries.
- `+ key` denotes one or more entries.

---

## 2. Document Structure

An ACTS document is a YAML file whose root is a map conforming to the `acts-document` rule.

```cddl
acts-document = {
  acts_version: text,              ; Version of the ACTS format (e.g., "1.0")
  spec_version: text,              ; A2A spec version these tests target (e.g., "1.0")
  ? spec_ref: text,                ; URL to the A2A specification
  ? metadata: metadata,
  ? variables: { * text => text }, ; Default variables available to all tests
  ? include: [+ text],             ; List of ACTS files to include (for master files)
  ? suites: [+ suite]              ; At least one of include or suites MUST be present
}

metadata = {
  ? title: text,
  ? description: text,
  ? authors: [+ text],
  ? license: text
}
```

An ACTS document MUST contain at least one of `suites` or `include`. A master file MAY use only `include` to reference other ACTS files without defining its own suites.

### Example

```yaml
acts_version: "1.0"
spec_version: "1.0"
spec_ref: "https://github.com/a2aproject/A2A/blob/main/docs/specification.md"

metadata:
  title: "A2A v1.0 Official Conformance Tests"
  description: "Canonical test suite for A2A protocol v1.0 implementations"

variables:
  baseUrl: "{{env.A2A_BASE_URL}}"

suites:
  - id: discovery
    name: "Agent Card Discovery"
    tests: [...]
```

---

## 3. Suites and Tests

### 3.1. Suite

A suite is a named group of related tests.

```cddl
suite = {
  id: text,                        ; Unique identifier (kebab-case)
  name: text,                      ; Human-readable name
  ? description: text,
  ? tags: [+ text],                ; Tags inherited by all tests in the suite
  tests: [+ test]
}
```

### 3.2. Test

A test is a single conformance scenario. It declares which protocol requirements it verifies, its conformance level, and an ordered list of steps.

```cddl
test = {
  id: text,                        ; Unique requirement ID (e.g., "CORE-SEND-001")
  name: text,                      ; Human-readable name
  ? description: text,             ; What this test verifies and why
  ? spec_ref: text,                ; Section reference in the A2A spec
  level: conformance-level,
  ? tags: [+ text],
  ? transport: [+ transport-binding],  ; Omit to apply to all bindings
  ? preconditions: preconditions,
  ? requires_behaviors: [+ text],  ; SUT behavior prefixes this test depends on (see §11)
  ? origin: text,                  ; URL to issue/PR where this test originated
  ? runner_requirements: [+ runner-requirement],
  steps: [+ step],
  ? assertions: [+ named-assertion]
}

conformance-level = "must" / "should" / "may"

transport-binding = "jsonrpc" / "grpc" / "rest"

runner-requirement =
  "webhook_endpoint" /         ; Runner must set up a webhook to receive push notifications
  "concurrent_streams" /       ; Runner must open multiple simultaneous streams
  "stream_disconnect" /        ; Runner must disconnect and reconnect mid-stream
  "auth_credentials" /         ; Runner must provide valid/invalid auth credentials
  "header_inspection" /        ; Runner must inspect HTTP response headers
  "fresh_connection"           ; Runner must open an independent transport connection
```

**Conformance levels** map to RFC 2119 keywords:

| Level | Meaning |
|-------|---------|
| `must` | Absolute requirement. Failure means the implementation is non-conformant. |
| `should` | Recommended behavior. Failure means the implementation is conformant but may have reduced interoperability. |
| `may` | Optional behavior. Passing provides additional interoperability. |

Tests MAY declare `runner_requirements` when execution depends on runner-managed capabilities that are not visible from the SUT alone, such as webhook provisioning, concurrent streams, reconnection behavior, injected credentials, or HTTP header inspection. Runners that cannot satisfy a declared requirement SHOULD skip the test with a clear reason.

Tests MAY also define a top-level `assertions` array for validations that run after all `steps` complete. This is useful for cross-step checks without adding a separate trailing `assertion-step`.

### 3.3. Preconditions

Preconditions describe what the SUT must advertise or support for the test to be applicable. If preconditions are not met, the runner MUST mark the test as **skipped**, not failed.

```cddl
preconditions = {
  ? capabilities: { * text => any },   ; Required AgentCard capability fields
  ? authentication: bool,              ; Whether the agent must require a credential
  ? skills: [+ { id: text }],          ; Required skill IDs in the AgentCard
  ? transport: [+ transport-binding],   ; Required transport binding
  ? extensions: [+ text],              ; Required extension URIs
  ? description: text                  ; Human-readable precondition summary
}
```

`capabilities` is matched against the `AgentCard.capabilities` object, whose members the A2A
specification fixes as `streaming`, `pushNotifications`, `extendedAgentCard` and `extensions`. A
precondition naming anything else can never be met by any agent card. Runners MUST skip such a
test, and SHOULD report it distinctly from an ordinary skip: "not applicable to this agent" and
"no agent could satisfy this" are different findings, and only the second is a defect in the test.

`authentication` is **not** among those members, and is a separate precondition for that reason:
A2A declares authentication at the top level of the card, in `securitySchemes` and
`securityRequirements`, and `AgentCapabilities` has no member for it. `authentication: true` is met
when the card declares at least one entry in **both** fields; `false` is met when it declares
neither. A runner MUST test presence only and MUST NOT inspect the shape of a declared scheme:
`SecurityScheme` is a union whose JSON encoding differs between SDK toolchains, and presence is all
the precondition needs.

The precondition exists because the server's obligation is itself conditional. A2A requires a server
to authenticate every request "based on the provided credentials **and its declared authentication
requirements**", so an agent that declares no requirement is not violating anything by serving an
unauthenticated request, and a test asserting rejection is genuinely not applicable to it. The one
exception is `Get Extended Agent Card`, whose authentication A2A mandates unconditionally; tests of
that operation MUST NOT declare this precondition, because doing so would let an agent escape the
requirement by declaring nothing.

A test that asserts a request is **rejected** for want of a credential SHOULD first establish, in an
earlier step of the same test, that the same operation on the same endpoint **succeeds** when the
credential is supplied. Without that control the test cannot distinguish a rejection on
authentication grounds from a rejection for any other reason, and it will report a pass against a
server that refuses the request for reasons of its own.

### Example

```yaml
- id: STREAM-ORDER-001
  name: "Streaming events never regress state"
  description: >
    When an agent streams status updates, the task state MUST
    follow the state machine and never move backward
    (e.g., COMPLETED must not be followed by WORKING).
  spec_ref: "specification.md#section-3.5.2"
  level: must
  tags: [streaming, ordering]
  preconditions:
    capabilities:
      streaming: true
  steps: [...]
```

---

## 4. Steps

Steps are the building blocks of a test. They execute sequentially within a test. Each step performs one action and optionally asserts expectations on the result.

**Test isolation:** Tests within a suite (or across suites) MUST NOT share state. Each test starts with a clean context — no tasks, captures, or side effects carry over from previous tests. Runners MAY execute tests in any order or in parallel.

```cddl
step = server-step / client-step / webhook-step / assertion-step / raw-step

server-step = {
  id: text,                         ; Unique within the test
  ? description: text,
  ? fresh_connection: bool,         ; Use an independent transport connection (§4.5)
  operation: abstract-operation,    ; Abstract A2A operation name
  params: request-params,           ; Parameters for the operation
  ? expect: expect-block,           ; Expected response assertions
  ? expect_error: expect-error,     ; Expected error (mutually exclusive with expect)
  ? expect_stream: expect-stream,   ; Streaming assertions (for streaming operations)
  ? capture: { + text => text },    ; Variable capture: varName => response.path
  ? assertions: [+ named-assertion], ; Post-step assertions on the step result
  ? repeat: repeat-config,          ; Polling/retry configuration
  ? delay_ms: int                   ; Delay before executing this step
}

client-step = {
  id: text,
  ? description: text,
  client_response: client-response, ; Canonical wire payload for the client to parse
  expect_parsed: { * text => assertion }, ; Assertions on the parsed result
  ? assertions: [+ named-assertion]
}

webhook-step = {
  id: text,
  ? description: text,
  expect_webhook: expect-webhook    ; Assertions on what the SUT pushed to the runner
}

assertion-step = {
  id: text,
  ? description: text,
  assertion: inline-assertion       ; Assert against a prior step's response
}

client-response = {
  operation: abstract-operation,    ; Abstract operation represented by the payload
  wire_payload: any                 ; Canonical transport payload for the client to parse
}
```

### 4.1. Abstract Operations

Tests reference abstract A2A operations rather than wire-level method names. The runner maps each abstract operation to the appropriate wire format for the transport binding under test.

```cddl
abstract-operation =
  "send_message" /
  "send_streaming_message" /
  "get_task" /
  "list_tasks" /
  "cancel_task" /
  "subscribe_to_task" /
  "get_agent_card" /
  "get_extended_agent_card" /
  "create_push_config" /
  "get_push_config" /
  "list_push_configs" /
  "delete_push_config"
```

The runner MUST translate each abstract operation to the correct wire representation:

| Abstract Operation | JSON-RPC Method | gRPC RPC | REST |
|---|---|---|---|
| `send_message` | `SendMessage` | `SendMessage` | `POST /message:send` |
| `send_streaming_message` | `SendStreamingMessage` | `SendStreamingMessage` | `POST /message:stream` |
| `get_task` | `GetTask` | `GetTask` | `GET /tasks/{id}` |
| `list_tasks` | `ListTasks` | `ListTasks` | `GET /tasks` |
| `cancel_task` | `CancelTask` | `CancelTask` | `POST /tasks/{id}:cancel` |
| `subscribe_to_task` | `SubscribeToTask` | `SubscribeToTask` | `POST /tasks/{id}:subscribe` |
| `get_agent_card` | *(HTTP GET)* | *(HTTP GET)* | `GET /.well-known/agent-card.json` |
| `get_extended_agent_card` | `GetExtendedAgentCard` | `GetExtendedAgentCard` | `GET /extendedAgentCard` |
| `create_push_config` | `CreateTaskPushNotificationConfig` | `CreateTaskPushNotificationConfig` | `POST /tasks/{id}/pushNotificationConfigs` |
| `get_push_config` | `GetTaskPushNotificationConfig` | `GetTaskPushNotificationConfig` | `GET /tasks/{id}/pushNotificationConfigs/{configId}` |
| `list_push_configs` | `ListTaskPushNotificationConfigs` | `ListTaskPushNotificationConfigs` | `GET /tasks/{id}/pushNotificationConfigs` |
| `delete_push_config` | `DeleteTaskPushNotificationConfig` | `DeleteTaskPushNotificationConfig` | `DELETE /tasks/{id}/pushNotificationConfigs/{configId}` |

### 4.2. Assertion Root

Different A2A operations return different response shapes. The **assertion root** — the object against which `expect`, `capture`, and `repeat.until` paths are resolved — depends on the operation:

| Operation | Response Type | Assertion Root |
|---|---|---|
| `send_message` | `SendMessageResponse` | The `SendMessageResponse` object (contains `task` or `message`) |
| `send_streaming_message` | Stream of `StreamResponse` | Per-event (see §7) |
| `get_task` | `Task` | The `Task` object directly |
| `list_tasks` | `ListTasksResponse` | The `ListTasksResponse` object (contains `tasks` array) |
| `cancel_task` | `Task` | The `Task` object directly |
| `subscribe_to_task` | Stream of `StreamResponse` | Per-event (see §7) |
| `get_agent_card` | `AgentCard` | The `AgentCard` object directly |
| `get_extended_agent_card` | `AgentCard` | The `AgentCard` object directly |
| `create_push_config` | `TaskPushNotificationConfig` | The `TaskPushNotificationConfig` object directly |
| `get_push_config` | `TaskPushNotificationConfig` | The `TaskPushNotificationConfig` object directly |
| `list_push_configs` | `ListTaskPushNotificationConfigsResponse` | The response object (contains `configs` array) |
| `delete_push_config` | *(empty)* | N/A |

For operations that return a wrapper (like `SendMessageResponse`), assertions reference fields within the wrapper. For operations that return a domain object directly (like `get_task` → `Task`), assertions reference fields on that object.

**Example — the difference matters:**

```yaml
# send_message returns SendMessageResponse → root includes task/message discriminator
- id: send
  operation: send_message
  expect:
    status: 200
    body:
      task:                         # SendMessageResponse.task
        id: {type: string}
        status:
          state: TASK_STATE_COMPLETED
  capture:
    taskId: task.id                 # path from SendMessageResponse root

# get_task returns Task directly → root IS the Task
- id: get
  operation: get_task
  params:
    id: "{{send.taskId}}"
  expect:
    status: 200
    body:
      id: "{{send.taskId}}"        # Task.id — no "task." prefix needed
      status:
        state: TASK_STATE_COMPLETED
```

The runner MUST unwrap transport-level framing (JSON-RPC envelope, gRPC message wrapper, HTTP response) before applying assertions. The assertion root is always the **A2A domain object**, not the transport wrapper.

### 4.3. Operation Parameters

Step `params` use the abstract A2A data model — not the wire format. The runner handles serialization.

If the `params` object includes a `message` and no `messageId` is specified, the runner MUST auto-generate a unique `messageId` (e.g., a UUID) for the message. The A2A specification requires every message to have a `messageId`.

```cddl
request-params = {
  ; For send_message / send_streaming_message:
  ? message: {
      role: text,                   ; e.g., "ROLE_USER"
      parts: [+ part],
      ? messageId: text,
      ? taskId: text,
      ? contextId: text,
      * text => any                 ; Additional fields
    },
  ? configuration: {
      ? returnImmediately: bool,
      ? historyLength: int,
      * text => any
    },

  ; For get_task / cancel_task / subscribe_to_task:
  ? id: text,                       ; Task ID
  ? historyLength: int,

  ; For list_tasks:
  ? contextId: text,
  ? cursor: text,
  ? pageSize: int,

  ; For push config operations. The request message is a TaskPushNotificationConfig,
  ; so its fields sit beside taskId rather than nested under a wrapper:
  ? taskId: text,
  ? url: text,
  ? token: text,
  ? authentication: { scheme: text, ? credentials: text },

  ; Catch-all for future fields:
  * text => any
}

; A2A `Part` is a flat object: exactly one of `text`, `raw`, `url` or `data`
; carries the content, and `filename`, `mediaType` and `metadata` are siblings.
part = {
  ? text: text,
  ? raw: text,                      ; base64-encoded bytes
  ? url: text,
  ? data: any,
  ? filename: text,
  ? mediaType: text,
  ? metadata: { * text => any },
  * text => any
}
```

### 4.4. Raw Wire Steps

For transport-specific tests that must assert exact wire-level behavior, steps MAY use `raw` and `expect` instead of `operation`/`params`/`expect`:

```cddl
raw-step = {
  id: text,
  ? description: text,
  raw: {
    method: "GET" / "POST" / "PUT" / "DELETE",
    path: text,
    ? headers: { * text => text },
    ? body: any,
    ? body_raw: text                ; Raw string body (for malformed JSON tests)
  },
  ? expect: expect-block,           ; Reuses the standard expect-block
  ? expect_error: expect-error,     ; Can also expect errors from raw steps
  ? expect_stream: expect-stream,   ; Streaming assertions, for raw streaming requests
  ? capture: { + text => text },
  ? assertions: [+ named-assertion]
}
```

Raw steps are used when the test must verify wire-level details that the abstract operation layer intentionally hides (e.g., HTTP status codes, header values, malformed input handling).

A raw request is sent exactly as written. The runner MUST NOT add or complete any part of it — in particular it MUST NOT supply the `A2A-Version` header or generate a `messageId`, both of which §12.4 requires for abstract operations. A raw body that carries a `message` therefore has to spell out its own `messageId`, which the A2A specification marks REQUIRED on every message.

> **Note:** Raw steps are inherently transport-specific. A test containing only raw steps MUST specify a `transport` filter.

---

### 4.5. Fresh Connection for Unary Operations

A unary `server-step` MAY set `fresh_connection: true`. Before sending that
operation, the runner MUST open an independent client transport with a connection
pool that cannot reuse any connection from earlier steps. A new HTTP/2 stream on
an existing connection does not satisfy this requirement. The runner MUST close
this independent transport after the response is consumed, including on failure.
The existing transport need not be closed.

The runner MUST preserve the target endpoint, protocol version, effective
credentials (including cookies), TLS configuration, and authorized principal.
This is connection isolation, not a test of cross-principal access or token
refresh. The request MUST be sent to the SUT; a cached client response is not
sufficient. If the runner cannot preserve those settings while opening an
independent connection, it MUST skip the test with a clear reason.

A test in which any step sets `fresh_connection: true` MUST include
`fresh_connection` in its `runner_requirements` and MUST declare a `transport`
filter limited to `jsonrpc` and `rest`. A runner lacking this capability MUST
skip such a test instead of falling back to its existing connection. In this
version, `fresh_connection: true` is limited to unary operations: it MUST NOT
be combined with `repeat` or `expect_stream`, or used with
`send_streaming_message` or `subscribe_to_task`. Omitting the field or setting
it to `false` leaves connection management unchanged and places no requirement
on the test's `runner_requirements` or `transport` filter.

For `SEC-AUTH-007`, the `tck-auth-required` behavior MUST keep the task in
`TASK_STATE_AUTH_REQUIRED`, with its status message available to `GetTask`,
until the client supplies authorization. The test supplies none. This fixture
contract does not impose a human-approval mechanism or expiry policy on agents.

## 5. Assertions

Assertions are the core of the format. They describe expected values using a compact DSL that can express exact matches, type checks, existence checks, and more.

### 5.1. Assertion Grammar

```cddl
assertion =
  exact-match /                     ; Bare value: exact equality
  assertion-object                  ; Map with assertion operators

exact-match = text / int / float / bool / null

assertion-object = {
  ; Type checking
  ? type: "string" / "number" / "boolean" / "array" / "object" / "null",

  ; Existence
  ? exists: true,                   ; Field is present (any value)
  ? absent: true,                   ; Field is NOT present

  ; String matching
  ? contains: text,                 ; Substring match
  ? matches: text,                  ; Regular expression match (ECMA-262)
  ? starts_with: text,
  ? ends_with: text,

  ; Numeric comparison
  ? gte: number,                    ; Greater than or equal
  ? lte: number,                    ; Less than or equal
  ? gt: number,                     ; Greater than
  ? lt: number,                     ; Less than

  ; Array length
  ? count: int,                     ; Exact array length
  ? count_gte: int,                 ; Length >= N
  ? count_lte: int,                 ; Length <= N

  ; Array elements
  ? items: { * text => assertion } / [+ { * text => assertion }],

  ; Enum / alternatives
  ? one_of: [+ (any / assertion)], ; Value is one of these

  ; Combinators
  ? all_of: [+ assertion],         ; All assertions must pass
  ? any_of: [+ assertion],         ; At least one assertion must pass
  ? not: assertion                  ; Assertion must NOT pass
}

number = int / float
```

**`items`** asserts on the elements of an array in the same map that constrains the array itself,
which the nesting rules of §5.2 cannot express (a single YAML node cannot be both the list §5.2
requires and the map an operator requires). It follows JSON Schema semantics: a **map** applies to
every element, a **list** applies positionally.

```yaml
supportedInterfaces:
  type: array
  count_gte: 1
  items:                             # applies to every element
    protocolVersion: {type: string}
```

**`one_of`** members are compared by value when they are scalars and evaluated as assertions when
they are maps. The second form is what expresses an alternation between two response shapes:

```yaml
one_of:
  - task: {status: {exists: true}}
  - status_update: {status: {exists: true}}
```

### 5.2. Assertion Paths and Nesting

Assertions in `expect` blocks use **YAML nesting** to mirror the structure of the response object. Each level of nesting corresponds to a level of object nesting in the response.

```yaml
expect:
  task:
    status:
      state: TASK_STATE_COMPLETED    # Asserts response.task.status.state
    artifacts:
      - parts:
          - text: {type: string}     # Asserts response.task.artifacts[0].parts[0].text
```

**Dot-path notation** (e.g., `artifacts[0].parts[0].text`) MUST NOT be used as YAML keys in `expect` blocks. YAML would parse `artifacts[0].parts[0].text` as a literal string key, not a path expression. Runners MUST interpret `expect` blocks as nested YAML maps that mirror the response structure.

The one exception is **`capture` paths** and **`repeat.until` expressions**, which use dot-path strings as *values* (not keys):

```yaml
capture:
  taskId: task.id                   # dot-path as a VALUE — this is correct
```

For **array access** in assertions, use YAML array syntax:

```yaml
expect:
  body:
    artifacts:
      - parts:                       # First artifact's parts
          - text: {type: string}     # First part is a text part
```

For assertions that must apply to **any element** in an array (rather than a specific index), use `assertion-step` or an `assertions` block with collection assertions (see §5.5).

When a path appears in a `capture` value, `repeat.until` expression, or `collection-match.path`, it uses dot-path notation with bracket indexing:

```
task.id                             ; Nested field
task.artifacts[0].parts[0].text     ; Array indexing
task.artifacts[*].parts[*]          ; Wildcard (collection assertions only)
```

### 5.3. Exact Match

A bare scalar value asserts exact equality:

```yaml
expect:
  body:
    task:
      status:
        state: TASK_STATE_COMPLETED   # exact string match
```

### 5.4. Operator Assertions

An assertion map applies one or more operators:

```yaml
expect:
  body:
    task:
      id: {type: string}                     # type check
      status:
        state: {one_of: [TASK_STATE_SUBMITTED, TASK_STATE_WORKING]}
      artifacts: {type: array, count_gte: 1} # combined operators
```

When multiple operators appear in one assertion map, they are combined with AND semantics — all operators must pass.

### 5.5. Collection Assertions

For asserting properties across array elements:

```cddl
inline-assertion = {
  source: text,                     ; Reference to a prior step's response
  ? any: collection-match,          ; At least one element matches
  ? all: collection-match,          ; Every element matches
  ? none: collection-match          ; No element matches
}

named-assertion = {
  ? id: text,
  ? description: text,
  source: text,                     ; Dot-path to a captured variable or prior step result
  ? path: text,                     ; Optional sub-path within the source
  ? match: assertion,               ; Direct assertion applied at source/path
  ? any: collection-match,          ; At least one element matches
  ? all: collection-match,          ; Every element matches
  ? none: collection-match          ; No element matches
}

collection-match = {
  path: text,                       ; Dot-path with wildcards (e.g., "task.artifacts[*].parts[*]")
  match: { * text => assertion }    ; Assertions each matching element must satisfy
}
```

A step MAY include an `assertions` array of `named-assertion` values that runs immediately after that step completes. Tests MAY also include a top-level `assertions` array evaluated after all steps complete. These forms are useful for cross-step validation and collection checks without introducing a separate trailing `assertion-step`.

### Example

```yaml
- id: verify-text-artifact
  assertion:
    source: "{{send.response}}"
    any:
      path: task.artifacts[*].parts[*]
      match:
        text: {type: string}
```

---

## 6. Expect Blocks

### 6.1. Standard Expect

For non-streaming operations, `expect` describes the expected response.

```cddl
expect-block = {
  ? status: assertion,               ; Expected HTTP status (default: 200 for success)
  ? headers: { * text => assertion }, ; Response header assertions (header names are case-insensitive)
  ? body: { * text => assertion }    ; Response body assertions
}
```

For abstract operations, assertions in `expect.body` apply to the unwrapped A2A response object described in §4.2. For raw steps, `expect.body` applies to the raw transport response body.

`status` is the HTTP response status. The gRPC binding produces no HTTP response, so there it is
the canonical transcoding of the RPC's gRPC status (`OK` → 200) — the same derivation A2A §5.4
applies to obtain its own HTTP column from its gRPC column. This is what allows a test that
asserts a status to remain binding-agnostic.

`headers` has no gRPC equivalent, because gRPC carries metadata rather than an HTTP header block.
A test that asserts on `headers` MUST therefore declare a `transport` filter excluding `grpc`,
unless the operation is one §4.1 maps to a plain HTTP GET on every binding. A runner MUST NOT
treat a header assertion as satisfied on a binding that cannot produce the value.

`headers` is the only way to verify requirements about response metadata — content types, caching
directives, authentication challenges — that never appear in the response body. Tests using it
SHOULD declare the `header_inspection` runner requirement.

### 6.2. Error Expect

For operations expected to fail, `expect_error` describes the expected error.

```cddl
expect-error = {
  ? error_type: a2a-error-type,      ; Abstract A2A error name
  ? message: assertion,              ; Assertion on the error message string
  ? details: assertion               ; Assertion on the error details array
}

a2a-error-type = a2a-specific-error / jsonrpc-standard-error

a2a-specific-error =
  "TaskNotFoundError" /
  "TaskNotCancelableError" /
  "PushNotificationNotSupportedError" /
  "UnsupportedOperationError" /
  "ContentTypeNotSupportedError" /
  "InvalidAgentResponseError" /
  "ExtendedAgentCardNotConfiguredError" /
  "ExtensionSupportRequiredError" /
  "VersionNotSupportedError"

jsonrpc-standard-error =
  "JSONParseError" /
  "InvalidRequestError" /
  "MethodNotFoundError" /
  "InvalidParamsError" /
  "InternalError"
```

`error_type` names the A2A error the SUT is required to return. It is OPTIONAL because some
requirements mandate that an operation fail without mandating which error it fails with; such a
test asserts only on `message` or `details`.

The runner MUST map each A2A-specific error type to the transport-specific representation. The
following values reproduce the canonical mappings in A2A §5.4 (Error Code Mappings):

| Abstract Error | JSON-RPC Code | gRPC Status | REST HTTP Status |
|---|---|---|---|
| `TaskNotFoundError` | -32001 | `NOT_FOUND` | 404 |
| `TaskNotCancelableError` | -32002 | `FAILED_PRECONDITION` | 400 |
| `PushNotificationNotSupportedError` | -32003 | `FAILED_PRECONDITION` | 400 |
| `UnsupportedOperationError` | -32004 | `FAILED_PRECONDITION` | 400 |
| `ContentTypeNotSupportedError` | -32005 | `INVALID_ARGUMENT` | 400 |
| `InvalidAgentResponseError` | -32006 | `INTERNAL` | 500 |
| `ExtendedAgentCardNotConfiguredError` | -32007 | `FAILED_PRECONDITION` | 400 |
| `ExtensionSupportRequiredError` | -32008 | `FAILED_PRECONDITION` | 400 |
| `VersionNotSupportedError` | -32009 | `FAILED_PRECONDITION` | 400 |

The standard JSON-RPC error codes in A2A §9.5 are defined for the JSON-RPC binding only; A2A
defines no gRPC or HTTP representation for them. A test naming one of these error types MUST
restrict itself to the JSON-RPC binding with a `transport` filter.

| Abstract Error | JSON-RPC Code |
|---|---|
| `JSONParseError` | -32700 |
| `InvalidRequestError` | -32600 |
| `MethodNotFoundError` | -32601 |
| `InvalidParamsError` | -32602 |
| `InternalError` | -32603 |

> **Note:** This mapping table is derived from the A2A specification. Runners MUST consult the normative A2A specification for authoritative error code mappings. If this table conflicts with the A2A specification, the A2A specification takes precedence.

HTTP and gRPC status codes are not injective: A2A §11.6 notes that several A2A error types share
a single HTTP status. Runners MUST therefore identify an error by the JSON-RPC `error.code`, or by
the `reason` field of the `google.rpc.ErrorInfo` object that A2A §11.6 requires in the error
details, and MUST NOT infer the error type from the status alone.

### Example

```yaml
- id: CORE-ERR-001
  name: "TaskNotFoundError on missing task"
  level: must
  steps:
    - id: get-missing
      operation: get_task
      params:
        id: "00000000-0000-0000-0000-000000000000"
      expect_error:
        error_type: TaskNotFoundError
        message: {type: string}
```

---

## 7. Streaming Assertions

Streaming operations (`send_streaming_message`, `subscribe_to_task`) return an ordered sequence of events rather than a single response. The `expect_stream` block provides assertions for this.

```cddl
expect-stream = {
  stream-assertions,                ; Applied to every stream the step opens

  ? timeout_ms: int,                ; Maximum time to wait for stream completion
  ? streams: [+ stream-plan]        ; Open one stream per entry, concurrently (§7.3)
}

stream-assertions = (
  ? min_count: int,                 ; Minimum number of events
  ? max_count: int,                 ; Maximum number of events
  ? ordering: ordering-rule,        ; Ordering constraint on task states

  ; Event-level assertions
  ? events: [+ event-assertion],

  ; Final event assertion
  ? final_event: { * text => assertion },

  ; All-events assertion (applied to every event)
  ? each_event: { * text => assertion }
)

stream-plan = {
  stream-assertions,                ; Applied to this stream alone
  ? description: text,              ; Names the stream in a failure report
  ? disconnect_after: int           ; Read this many events, then hang up (§7.3)
}

ordering-rule = "monotonic_state"   ; Task states never regress

event-assertion = {
  ? description: text,
  ? match: "exact_position" / "any_position",  ; Default: exact_position
  ? index: int,                     ; Specific event index (0-based)

  ; Exactly one of these StreamResponse payload types:
  ? status_update: { * text => assertion },
  ? artifact_update: { * text => assertion },
  ? task: { * text => assertion },
  ? message: { * text => assertion },

  ; Or a generic assertion on the event:
  * text => assertion
}
```

A stream event is a `StreamResponse`, a oneof over `task`, `message`, `status_update` and
`artifact_update`. `event-assertion`, `final_event` and `each_event` may address it in either of
two forms, and a runner MUST support both:

- **Discriminated** — the payload arm is named, as above. This is the form that distinguishes one
  kind of event from another, so `{message: {...}}` MUST NOT match a status update.
- **Direct** — the assertion addresses the fields of the payload itself, without naming the arm,
  as in `final_event: {status: {state: TASK_STATE_COMPLETED}}` against a `TaskStatusUpdateEvent`.

Because the JSON bindings serialize the oneof with the ProtoJSON field naming of A2A §5.5, the
discriminator arrives on the wire as `statusUpdate` and `artifactUpdate`. Runners MUST accept both
that spelling and the `status_update` / `artifact_update` spelling used in this specification.

### 7.1. Ordering Rules

When `ordering: monotonic_state` is specified, the runner MUST verify that task state transitions in the event stream follow the A2A state machine and never regress illegally.

The A2A task states are:

- **Non-terminal:** `TASK_STATE_SUBMITTED`, `TASK_STATE_WORKING`
- **Interrupted:** `TASK_STATE_INPUT_REQUIRED`, `TASK_STATE_AUTH_REQUIRED`
- **Terminal:** `TASK_STATE_COMPLETED`, `TASK_STATE_FAILED`, `TASK_STATE_CANCELED`, `TASK_STATE_REJECTED`

The following transitions are **illegal** and MUST cause a test failure. This list is exhaustive:
a transition it does not name MUST be accepted.

- Any state → `TASK_STATE_SUBMITTED` (`TASK_STATE_SUBMITTED` is only the initial state)
- Any terminal state → any state (terminal states are final)

A state MAY repeat (e.g., multiple `TASK_STATE_WORKING` events).

The rule is deliberately not a linear progression, and a runner MUST NOT reject a transition on
the grounds that it skipped an intermediate state. The A2A specification allows an agent to
complete a task without ever reporting `TASK_STATE_WORKING`, and to reject one during initial
creation, so `TASK_STATE_SUBMITTED → TASK_STATE_COMPLETED` and
`TASK_STATE_SUBMITTED → TASK_STATE_REJECTED` are both legal. Recovery from an interrupted state
(`TASK_STATE_INPUT_REQUIRED → TASK_STATE_WORKING`, `TASK_STATE_AUTH_REQUIRED → TASK_STATE_WORKING`)
is likewise legal: the interrupting condition was resolved.

### Example

```yaml
- id: CORE-STREAM-001
  name: "Basic streaming lifecycle"
  level: must
  preconditions:
    capabilities:
      streaming: true
  steps:
    - id: stream
      operation: send_streaming_message
      params:
        message:
          role: ROLE_USER
          parts:
            - text: "generate streaming output"
      expect_stream:
        min_count: 2
        ordering: monotonic_state
        events:
          - description: "A status update to WORKING"
            match: any_position
            status_update:
              status:
                state: TASK_STATE_WORKING
          - description: "At least one artifact update"
            match: any_position
            artifact_update:
              artifact:
                parts: {count_gte: 1}
        final_event:
          one_of:
            - task:
                status:
                  state: TASK_STATE_COMPLETED
            - status_update:
                status:
                  state: TASK_STATE_COMPLETED
```

---

## 7.2. Push Delivery Assertions

A push notification is a request the **SUT** makes, to a URL the runner supplied. It appears in
no response, so none of the assertion blocks above can reach it: a test that registers a push
configuration and stops has shown that the configuration API works and nothing about delivery.
`expect_webhook` is the only construct whose subject is an inbound request.

```cddl
expect-webhook = {
  task_id: text,                    ; Whose notifications to read; usually a captured id
  ? min_count: int,                 ; Deliveries required before the step passes. Default 1
  ? timeout_ms: int,                ; How long to wait for them. Default 10000
  ? each_event: { * text => assertion },  ; Applied to every delivered payload
  ? final_event: { * text => assertion }, ; Applied to the most recent delivery
  ? token: assertion                ; The notification token the SUT must echo back
}
```

A webhook step carries no `expect`, `expect_error`, `expect_stream`, `capture` or `repeat`: those
address a reply to a request the runner made, and this step makes none.

A runner MUST poll until `min_count` deliveries have arrived or `timeout_ms` elapses, and MUST
fail the step when too few arrived, reporting how many did. Delivery is asynchronous, so a fixed
wait would make a slow SUT indistinguishable from a silent one.

A test using `expect_webhook` MUST declare `runner_requirements: [webhook_endpoint]`. A runner
with no receiver of its own cannot host the URL the SUT calls back on, and MUST skip rather than
report a failure it caused itself.

`token` addresses the `X-A2A-Notification-Token` header carried on the delivery, which is how a
receiver tells an authentic push from a forged one. It is the only part of push authentication a
conformance runner can observe: whether a client *rejects* a forged call is a property of the
client, not of the agent under test.

```yaml
- id: set-config
  operation: create_push_config
  params:
    taskId: "{{create.taskId}}"
    url: "{{webhookUrl}}"
    token: "acts-push-token"

- id: delivered
  expect_webhook:
    task_id: "{{create.taskId}}"
    min_count: 1
    token: "acts-push-token"
    each_event:
      any_of:
        - task:
            id: "{{create.taskId}}"
        - statusUpdate:
            taskId: "{{create.taskId}}"
```

---

## 7.3. Concurrent Streams and Disconnection

Some requirements are about the connections rather than the events on them: that an agent serves
two subscribers to one task at once, and that it keeps serving one when the other goes away.
Neither is observable from a single stream read to its end, however many assertions are made
about the events it delivered.

`streams` opens one stream per entry, **concurrently**, all from the step's single request. The
assertions in the enclosing `expect_stream` apply to every stream; those in a `stream-plan` apply
to that stream alone. A step that omits `streams` opens one stream, as before.

A runner MUST issue the same request for every stream in a set. Concurrent streams are
subscribers to one thing, so a runner that rebuilt the request per stream — generating a fresh
`messageId` for each, as §12.4 requires it to do once — would be observing several different
tasks and could conclude nothing about any of them.

`disconnect_after` reads that many events and then **closes the connection**. A runner MUST
actually close it, not merely stop reading: an abandoned response is closed eventually by
whatever reclaims it, by which time the stream has ended and the SUT has observed no mid-stream
disconnect at all.

The two controls are independent. `disconnect_after` on the only stream of a step is the
disconnect half of a resubscribe test; combined with `streams` it is what makes the members of a
set differ.

Restrictions, all of which exist to stop a test passing without exercising what it names:

- A test whose step opens more than one stream MUST declare
  `runner_requirements: [concurrent_streams]`, and one using `disconnect_after` MUST declare
  `stream_disconnect`. A runner lacking either MUST skip the test. Prose in `description` is not
  a declaration: `STREAM-MULTI-001`, `STREAM-MULTI-002` and `STREAM-RESUB-001` each described a
  capability no runner had, executed a single undisturbed stream instead, and passed.
- `max_count` MUST NOT appear on a plan with `disconnect_after`: the runner stops first, so the
  limit cannot be exceeded.
- `min_count` on such a plan MUST NOT exceed `disconnect_after`, which no stream could satisfy.
- `timeout_ms` bounds the step, not one stream of it, and MUST NOT appear on a plan.
- `capture` MUST NOT appear on a step opening more than one stream; which stream a value came
  from would be decided by arrival order.

A runner MUST report which stream a failure came from, naming it by its `description` where one
is given.

```yaml
- id: subscribe
  operation: subscribe_to_task
  params:
    id: "{{start.taskId}}"
  expect_stream:
    min_count: 1
    streams:
      - description: "hangs up after one event"
        disconnect_after: 1
      - description: "stays subscribed"
        ordering: monotonic_state
        final_event:
          status:
            state: TASK_STATE_COMPLETED
```

---

## 8. Variables and Capture

### 8.1. Variables

ACTS supports variable interpolation using double-brace syntax: `{{expression}}`.

```cddl
; Variable reference syntax (within text values):
;   {{variableName}}       — top-level variable
;   {{stepId.varName}}     — captured variable from a prior step
;   {{env.ENV_VAR_NAME}}   — environment variable
;   {{$uuid}}              — generate a fresh UUID (each occurrence produces a new value)
```

Variables defined in the document-level `variables` map are available to all tests. Variables captured in a step (via `capture`) are scoped to that test and available in subsequent steps.

### 8.2. Capture

A `capture` block extracts values from a response for use in later steps.

```cddl
; In a step:
capture = { + text => text }
; Key:   variable name to assign
; Value: dot-path into the response
```

### Example

```yaml
steps:
  - id: create
    operation: send_message
    params:
      message:
        role: ROLE_USER
        parts:
          - text: "start a task"
    capture:
      taskId: task.id
      contextId: task.contextId

  - id: retrieve
    operation: get_task
    params:
      id: "{{create.taskId}}"
    expect:
      status: 200
      body:
        id: "{{create.taskId}}"
        status:
          state: TASK_STATE_COMPLETED
```

When the runner resolves `{{create.taskId}}`, it substitutes the value captured from the `create` step's response at the path `task.id`.

---

## 9. Polling and Retry

Some A2A patterns involve polling (e.g., `returnImmediately: true` followed by `GetTask` until completion). The `repeat` block on a step instructs the runner to re-execute the step until a condition is met.

```cddl
repeat-config = {
  until: text,                      ; Condition expression (see below)
  ? max_attempts: int,              ; Maximum retry attempts (default: 10)
  ? delay_ms: int,                  ; Delay between attempts in milliseconds (default: 1000)
  ? backoff: "none" / "linear" / "exponential"  ; Backoff strategy (default: "none")
}
```

### 9.1. Until Expressions

The `until` field contains a condition expression. The following forms are supported:

```
path == value                       ; Equality
path != value                       ; Inequality
path in [value1, value2, ...]       ; Value is one of the listed values
```

Where `path` is a dot-path into the step's response, `value` is a literal to compare against, and `[value1, value2, ...]` is a list of acceptable values. The runner re-executes the step until the expression evaluates to true or `max_attempts` is exhausted.

If `max_attempts` is exhausted without the condition becoming true, the step MUST be marked as failed.

### Example

```yaml
- id: poll
  operation: get_task
  params:
    id: "{{start.taskId}}"
  expect:
    status: 200
    body:
      status:
        state: {type: string}
  repeat:
    until: status.state in [TASK_STATE_COMPLETED, TASK_STATE_FAILED]
    max_attempts: 15
    delay_ms: 2000
    backoff: linear
```

---

## 10. Client Tests

Most ACTS tests verify server behavior: send a request, check the response. Client tests invert this: they provide a canonical wire payload and assert that the client (SDK) parses it correctly.

```cddl
client-step = {
  id: text,
  ? description: text,
  client_response: client-response,
  expect_parsed: { * text => assertion },
  ? assertions: [+ named-assertion]
}

client-response = {
  operation: abstract-operation,
  wire_payload: any
}
```

Client tests are valuable for catching interop bugs: they ensure that every SDK can parse responses produced by any other conformant SDK. The `client_response` payloads in the official test suite represent the canonical wire format for each abstract operation.

A `wire_payload` is a canned response, but a JSON-RPC client correlates a response to its request by `id`, and it generates that `id` itself at call time. A fixed `id` in the payload can therefore never be the one the client is waiting for, and a client that validates the correlation — as JSON-RPC 2.0 requires — will reject the payload before parsing any of it. Where a `wire_payload` carries a JSON-RPC envelope, the runner MUST replace its `id` with the `id` of the request the client actually issued. The value written in the test file is a placeholder and carries no meaning.

### Example

```yaml
- id: CLIENT-PARSE-001
  name: "Client parses a canonical SendMessage task response"
  level: must
  steps:
    - id: parse
      client_response:
        operation: send_message
        wire_payload:
          jsonrpc: "2.0"
          id: "1"
          result:
            task:
              id: "abc-123"
              contextId: "ctx-456"
              status:
                state: TASK_STATE_COMPLETED
                timestamp: "2026-01-01T00:00:00Z"
              artifacts:
                - artifactId: "art-1"
                  parts:
                    - text: "hello world"
      expect_parsed:
        task:
          id: "abc-123"
          status:
            state: TASK_STATE_COMPLETED
          artifacts:
            - parts:
                - text: "hello world"
```

---

## 11. SUT Behavior Contract

ACTS tests are declarative: they describe what to send and what to expect. But to produce deterministic, verifiable responses, the SUT must exhibit specific behaviors in response to specific inputs.

ACTS uses a **message-prefix convention**: the text content of the first message part signals to the SUT what behavior to exhibit. This eliminates the need for a side-channel API to control the SUT.

### 11.1. Behavior Definition

```cddl
sut-behaviors = {
  acts_version: text,
  behaviors: [+ behavior]
}

behavior = {
  prefix: text,                     ; Message text prefix that triggers this behavior
  description: text,                ; What the SUT should do
  ? response_type: "task" / "message",
  ? terminal_state: text,           ; Expected terminal TaskState
  ? artifacts: [+ artifact-spec],   ; Artifacts to include in the response
  ? delay_ms: int,                  ; Simulated processing delay
  ? streaming: bool                 ; Whether this applies to streaming requests
}

artifact-spec = {
  ? text: text,
  ? data: any,
  ? raw: text,                      ; base64-encoded bytes
  ? url: text,
  ? filename: text,
  ? mediaType: text
}
```

### 11.2. Standard Prefixes

The following prefixes form the standard SUT behavior contract. Any SUT that implements these behaviors can be tested with the official ACTS test suite.

| Prefix | Behavior |
|--------|----------|
| `tck-complete-task` | Complete the task with a text response message. |
| `tck-input-required` | Return task in `TASK_STATE_INPUT_REQUIRED` state. |
| `tck-auth-required` | Return task in `TASK_STATE_AUTH_REQUIRED` state with a status message describing the required authorization. Keep that state and message retrievable by `GetTask` until authorization is supplied. |
| `tck-reject-task` | Reject the task with an error. |
| `tck-message-response` | Return a `Message` (not a `Task`). |
| `tck-artifact-text` | Complete with a text artifact. |
| `tck-artifact-file` | Complete with a file artifact (inline bytes). |
| `tck-artifact-file-url` | Complete with a file URL artifact. |
| `tck-artifact-data` | Complete with a structured data artifact. |
| `tck-long-running` | Simulate long-running work (delayed completion). |
| `tck-multi-turn` | Require multiple turns (INPUT_REQUIRED → done). |
| `tck-cancel` | Accept and remain in WORKING state until canceled. |
| `tck-stream-basic` | Stream: status(working) → artifact → status(completed). |
| `tck-stream-chunked` | Stream: chunked artifact across multiple events. |
| `tck-task-failure` | Complete with `TASK_STATE_FAILED` and error message. |

### Example SUT Behaviors File

```yaml
acts_version: "1.0"
behaviors:
  - prefix: "tck-complete-task"
    description: "Complete the task with a text response"
    response_type: task
    terminal_state: TASK_STATE_COMPLETED

  - prefix: "tck-message-response"
    description: "Return a direct Message, not a Task"
    response_type: message

  - prefix: "tck-artifact-text"
    description: "Complete with a text artifact"
    response_type: task
    terminal_state: TASK_STATE_COMPLETED
    artifacts:
      - text: "Generated text content"

  - prefix: "tck-long-running"
    description: "Simulate long-running processing"
    response_type: task
    terminal_state: TASK_STATE_COMPLETED
    delay_ms: 5000

  - prefix: "tck-stream-basic"
    description: "Stream status updates and an artifact"
    response_type: task
    terminal_state: TASK_STATE_COMPLETED
    streaming: true
    artifacts:
      - text: "Streamed content"
```

---

## 12. Runner Requirements

This section defines requirements for ACTS-compliant test runners.

### 12.1. Input

A runner MUST accept one or more ACTS YAML files (or equivalent JSON). A runner MUST validate input against the ACTS structure defined in this specification before executing tests.

### 12.2. Variable Resolution

A runner MUST resolve variables in the following order of precedence (highest first):

1. Step-level captured variables (`{{stepId.varName}}`)
2. Document-level `variables` map
3. Environment variables (`{{env.VAR_NAME}}`)
4. Built-in generators (`{{$uuid}}`)

If a variable cannot be resolved, the runner MUST fail the step with a clear error message.

**Runner-provided variables.** Some values a test needs are not properties of the SUT and
cannot be written as literals: a credential, or a resource belonging to a principal other than
the one the runner acts as. A runner MUST supply the following, and a test that references one
MUST declare the corresponding `runner_requirement` so a runner that cannot supply it skips the
test rather than failing it — the gap is in the runner, not the SUT:

| Variable | Requirement | What the runner MUST supply |
| --- | --- | --- |
| `insufficientAuthToken` | `auth_credentials` | A credential that authenticates but does not authorize, so a test can tell a 403 apart from a 401. |
| `otherUserTaskId` | `auth_credentials` | The id of a task belonging to a different principal, so a test can check that an inaccessible resource is not distinguishable from an absent one. |
| `webhookUrl` | `webhook_endpoint` | A URL the runner is listening on, so the SUT's push notifications arrive somewhere a test can assert against with `expect_webhook` (§7.2). A literal cannot serve: an address nobody answers makes every delivery test vacuous. |

`baseUrl` is also runner-provided; it is defined in §12.4 alongside the other protocol-level
inputs.

The *valid* credential is deliberately not a variable. A runner presents it on abstract
operations as a matter of protocol compliance (§12.4), and raw steps are sent exactly as written
(§4.4), so a test needing a request to go out **without** a credential gets that by writing no
`Authorization` header, and one needing a bad credential names `insufficientAuthToken`. A
`validAuthToken` variable would let an author write a raw step whose meaning depends on how the
runner is configured rather than on the text of the test.

### 12.3. Transport Mapping

A runner MUST support at least one transport binding. When a test specifies `transport`, the runner MUST skip the test if it does not support any of the listed bindings. When `transport` is omitted, the runner MUST execute the test against whichever binding(s) it supports.

### 12.4. Protocol Compliance

When executing abstract operations, the runner MUST produce protocol-compliant requests:

- **A2A-Version header:** The runner MUST include the `A2A-Version` header (or gRPC metadata equivalent) on all requests, set to the `spec_version` from the ACTS document, unless the test is specifically testing version negotiation behavior (e.g., VER-* tests that deliberately omit or alter the header).
- **messageId generation:** If a request includes a `message` and no `messageId` is specified in the test, the runner MUST auto-generate a unique `messageId` (e.g., a UUID). The A2A specification requires every message to have a `messageId`.
- **JSON-RPC envelope:** For JSON-RPC transport, the runner MUST wrap the request parameters in a valid JSON-RPC 2.0 request object (with `jsonrpc`, `method`, and `id` fields) and unwrap the JSON-RPC envelope from responses before applying assertions.
- **Base URL:** The runner MUST be configurable with the SUT's base URL. The document-level `baseUrl` variable is available for raw wire steps that construct URLs manually, but abstract operations derive the URL from the runner's configuration and the operation's standard path.

### 12.5. Precondition Evaluation

Before executing a test, the runner MUST evaluate its `preconditions`. If the SUT does not meet the preconditions (e.g., its agent card does not advertise the required capabilities), the runner MUST mark the test as **skipped**.

### 12.6. Reporting

A runner SHOULD produce a structured report containing, for each test:

- Test ID and name
- Conformance level
- Result: `pass`, `fail`, `skip`, or `error`
- For failures: which step failed, which assertion failed, expected vs. actual values
- Execution time

Runners MUST support the structured JSON report format defined in §13. Runners MAY additionally produce other formats (JUnit XML, HTML, TAP, etc.).

### 12.7. Conformance Summary

A runner SHOULD produce a conformance summary categorized by level:

```
MUST:   45/47 passed (2 skipped)
SHOULD: 12/15 passed (1 failed, 2 skipped)
MAY:     8/10 passed (2 skipped)
```

An implementation is considered **A2A conformant** if and only if all `must`-level tests pass (excluding skipped tests whose preconditions were not met).

---

## 13. Report Format

Runners MUST be capable of producing a **JSON report** conforming to the schema below. This enables dashboards, CI systems, and certification portals to consume results from any runner implementation.

### 13.1. Report Document

```cddl
acts-report = {
  acts_version: text,                ; ACTS format version used
  spec_version: text,                ; A2A protocol version tested
  generated_at: text,                ; ISO 8601 timestamp
  sdk: sdk-info,
  transport: transport-binding,
  ? environment: { * text => text }, ; OS, runtime version, etc.
  summary: summary,
  suites: [+ suite-result]
}

sdk-info = {
  name: text,                        ; e.g., "a2a-python", "a2a-dotnet"
  version: text,                     ; SDK version string
  language: text,                    ; e.g., "python", "csharp", "go"
  ? repository: text                 ; URL to SDK source
}

transport-binding = "jsonrpc" / "grpc" / "rest"
```

### 13.2. Summary

```cddl
summary = {
  total: int,
  passed: int,
  failed: int,
  skipped: int,
  errors: int,                       ; Runner errors (not test failures)
  duration_ms: int,
  by_level: {
    must: level-summary,
    should: level-summary,
    may: level-summary
  }
}

level-summary = {
  total: int,
  passed: int,
  failed: int,
  skipped: int,
  errors: int
}
```

### 13.3. Suite and Test Results

```cddl
suite-result = {
  id: text,
  name: text,
  tests: [+ test-result]
}

test-result = {
  id: text,                          ; Matches the test id from the ACTS file
  name: text,
  level: "must" / "should" / "may",
  result: "pass" / "fail" / "skip" / "error",
  duration_ms: int,
  ? skip_reason: text,               ; Why the test was skipped
  ? failure: failure-detail,
  ? steps: [+ step-result]           ; Optional per-step breakdown
}

failure-detail = {
  message: text,                     ; Human-readable failure description
  ? step_id: text,                   ; Which step failed
  ? expected: text,                  ; Expected value (stringified)
  ? actual: text,                    ; Actual value (stringified)
  ? assertion_path: text             ; Dot-path to the failed field
}

step-result = {
  id: text,
  result: "pass" / "fail" / "skip" / "error",
  duration_ms: int,
  ? failure: failure-detail
}
```

### 13.4. Example Report

```json
{
  "acts_version": "1.0",
  "spec_version": "1.0",
  "generated_at": "2025-05-25T21:00:00Z",
  "sdk": {
    "name": "a2a-python",
    "version": "0.3.1",
    "language": "python",
    "repository": "https://github.com/a2aproject/a2a-python"
  },
  "transport": "jsonrpc",
  "environment": {
    "os": "ubuntu-24.04",
    "runtime": "python 3.12.3",
    "ci": "github-actions"
  },
  "summary": {
    "total": 42,
    "passed": 39,
    "failed": 2,
    "skipped": 1,
    "errors": 0,
    "duration_ms": 12345,
    "by_level": {
      "must": { "total": 30, "passed": 28, "failed": 2, "skipped": 0, "errors": 0 },
      "should": { "total": 8, "passed": 8, "failed": 0, "skipped": 0, "errors": 0 },
      "may": { "total": 4, "passed": 3, "failed": 0, "skipped": 1, "errors": 0 }
    }
  },
  "suites": [
    {
      "id": "core-operations",
      "name": "Core Operations",
      "tests": [
        {
          "id": "CORE-SEND-001",
          "name": "SendMessage returns a completed task",
          "level": "must",
          "result": "pass",
          "duration_ms": 234
        },
        {
          "id": "CORE-GET-001",
          "name": "GetTask returns current state",
          "level": "must",
          "result": "fail",
          "duration_ms": 156,
          "failure": {
            "message": "Expected state TASK_STATE_COMPLETED but got TASK_STATE_WORKING",
            "step_id": "verify",
            "expected": "TASK_STATE_COMPLETED",
            "actual": "TASK_STATE_WORKING",
            "assertion_path": "status.state"
          }
        }
      ]
    }
  ]
}
```

### 13.5. Report File Naming

Report files SHOULD follow the naming convention:

```
acts-report-{sdk}-{transport}-{timestamp}.json
```

For example: `acts-report-a2a-python-jsonrpc-20250525T210000Z.json`

---

## 14. Requirement ID Scheme

Every test MUST have a unique `id` that serves as its requirement identifier. IDs follow the pattern:

```
CATEGORY-AREA-NNN
```

Where:

| Prefix | Category |
|--------|----------|
| `CORE` | Core operations (SendMessage, GetTask, CancelTask, ListTasks) |
| `STREAM` | Streaming (SendStreamingMessage, SubscribeToTask, event ordering) |
| `PUSH` | Push notifications (config CRUD, webhook delivery) |
| `CARD` | Agent Card discovery and structure |
| `DM` | Data model and serialization (field naming, enums, timestamps) |
| `JSONRPC` | JSON-RPC binding-specific behavior |
| `GRPC` | gRPC binding-specific behavior |
| `REST` | HTTP+JSON/REST binding-specific behavior |
| `VER` | Version negotiation |
| `INTEROP` | Tests derived from cross-SDK interop bugs |
| `CLIENT` | Client-side parsing tests (`client_response` payloads) |

The `AREA` component provides finer grouping within a category (e.g., `SEND`, `GET`, `CANCEL`, `ERR`, `HIST`, `SSE`, `FMT`).

---

## 15. Complete Example

The following is a complete, minimal ACTS file demonstrating the key features.

```yaml
acts_version: "1.0"
spec_version: "1.0"

metadata:
  title: "A2A v1.0 Core Conformance Tests (Excerpt)"

variables:
  baseUrl: "{{env.A2A_BASE_URL}}"

suites:
  - id: core-operations
    name: "Core Operations"
    tests:

      # ── SendMessage: completed task ─────────────────────────────
      - id: CORE-SEND-001
        name: "SendMessage returns a completed task"
        description: >
          Send a message to the agent. The response MUST contain a Task
          in TASK_STATE_COMPLETED state.
        spec_ref: "specification.md#3.1.1"
        level: must
        tags: [send-message, task]
        requires_behaviors: [tck-complete-task]
        steps:
          - id: send
            operation: send_message
            params:
              message:
                role: ROLE_USER
                parts:
                  - text: "tck-complete-task hello"
            expect:
              status: 200
              body:
                task:
                  id: {type: string}
                  status:
                    state: TASK_STATE_COMPLETED
            capture:
              taskId: task.id
              contextId: task.contextId

          - id: get
            operation: get_task
            params:
              id: "{{send.taskId}}"
            expect:
              status: 200
              body:
                id: "{{send.taskId}}"
                status:
                  state: TASK_STATE_COMPLETED

      # ── SendMessage: message-only response ──────────────────────
      - id: CORE-SEND-003
        name: "SendMessage returns a Message (not a Task)"
        description: >
          When the agent handles a request without creating a task,
          it MUST return a Message with role ROLE_AGENT.
        spec_ref: "specification.md#3.1.1"
        level: must
        tags: [send-message, message-only]
        requires_behaviors: [tck-message-response]
        steps:
          - id: send
            operation: send_message
            params:
              message:
                role: ROLE_USER
                parts:
                  - text: "tck-message-response hello"
            expect:
              status: 200
              body:
                message:
                  role: ROLE_AGENT
                  parts: {count_gte: 1}

      # ── CancelTask ─────────────────────────────────────────────
      - id: CORE-CANCEL-001
        name: "CancelTask cancels a working task"
        spec_ref: "specification.md#3.1.5"
        level: must
        tags: [cancel, task]
        requires_behaviors: [tck-cancel]
        steps:
          - id: start
            operation: send_message
            params:
              message:
                role: ROLE_USER
                parts:
                  - text: "tck-cancel start work"
              configuration:
                returnImmediately: true
            expect:
              status: 200
              body:
                task:
                  status:
                    state: {one_of: [TASK_STATE_SUBMITTED, TASK_STATE_WORKING]}
            capture:
              taskId: task.id

          - id: cancel
            operation: cancel_task
            params:
              id: "{{start.taskId}}"
            expect:
              status: 200
              body:
                id: "{{start.taskId}}"
                status:
                  state: TASK_STATE_CANCELED

      # ── Error: TaskNotFound ─────────────────────────────────────
      - id: CORE-ERR-001
        name: "GetTask with nonexistent ID returns TaskNotFoundError"
        spec_ref: "specification.md#4.2"
        level: must
        tags: [error, task-not-found]
        steps:
          - id: get-missing
            operation: get_task
            params:
              id: "00000000-0000-0000-0000-000000000000"
            expect_error:
              error_type: TaskNotFoundError
              message: {type: string}

      # ── Streaming ───────────────────────────────────────────────
      - id: CORE-STREAM-001
        name: "Basic streaming lifecycle"
        spec_ref: "specification.md#3.1.2"
        level: must
        tags: [streaming]
        requires_behaviors: [tck-stream-basic]
        preconditions:
          capabilities:
            streaming: true
        steps:
          - id: stream
            operation: send_streaming_message
            params:
              message:
                role: ROLE_USER
                parts:
                  - text: "tck-stream-basic hello"
            expect_stream:
              min_count: 2
              ordering: monotonic_state
              final_event:
                task:
                  status:
                    state: TASK_STATE_COMPLETED

      # ── Multi-turn ──────────────────────────────────────────────
      - id: CORE-MULTI-001
        name: "Multi-turn conversation with INPUT_REQUIRED"
        spec_ref: "specification.md#3.1.1"
        level: must
        tags: [multi-turn, input-required]
        requires_behaviors: [tck-multi-turn]
        steps:
          - id: turn1
            operation: send_message
            params:
              message:
                role: ROLE_USER
                parts:
                  - text: "tck-multi-turn start"
            expect:
              status: 200
              body:
                task:
                  status:
                    state: TASK_STATE_INPUT_REQUIRED
            capture:
              taskId: task.id
              contextId: task.contextId

          - id: turn2
            operation: send_message
            params:
              message:
                role: ROLE_USER
                taskId: "{{turn1.taskId}}"
                contextId: "{{turn1.contextId}}"
                parts:
                  - text: "done"
            expect:
              status: 200
              body:
                task:
                  id: "{{turn1.taskId}}"
                  status:
                    state: TASK_STATE_COMPLETED

      # ── Polling ─────────────────────────────────────────────────
      - id: CORE-EXEC-001
        name: "Long-running task with polling"
        spec_ref: "specification.md#3.1.1"
        level: must
        tags: [long-running, polling]
        requires_behaviors: [tck-long-running]
        steps:
          - id: start
            operation: send_message
            params:
              message:
                role: ROLE_USER
                parts:
                  - text: "tck-long-running start"
              configuration:
                returnImmediately: true
            expect:
              status: 200
              body:
                task:
                  status:
                    state: {one_of: [TASK_STATE_SUBMITTED, TASK_STATE_WORKING]}
            capture:
              taskId: task.id

          - id: poll
            operation: get_task
            params:
              id: "{{start.taskId}}"
            expect:
              status: 200
              body:
                status:
                  state: {type: string}
            repeat:
              until: status.state in [TASK_STATE_COMPLETED, TASK_STATE_FAILED]
              max_attempts: 15
              delay_ms: 2000

  - id: discovery
    name: "Agent Card Discovery"
    tests:

      - id: CARD-DISC-001
        name: "Agent card is retrievable"
        spec_ref: "specification.md#5"
        level: must
        tags: [discovery, agent-card]
        steps:
          - id: get-card
            operation: get_agent_card
            params: {}
            expect:
              status: 200
              body:
                name: {type: string}
                supportedInterfaces: {type: array, count_gte: 1}
                skills: {type: array}

  - id: data-model
    name: "Data Model & Serialization"
    tests:

      - id: DM-SERIAL-001
        name: "JSON serialization uses camelCase field names"
        spec_ref: "specification.md#2.3"
        level: must
        transport: [jsonrpc, rest]
        tags: [serialization, wire-format]
        steps:
          - id: send
            operation: send_message
            params:
              message:
                role: ROLE_USER
                parts:
                  - text: "tck-complete-task camelCase test"
            expect:
              status: 200
              body:
                task:
                  id: {type: string}
            # Runner must additionally verify raw response keys are camelCase

      - id: DM-SERIAL-005
        name: "Server ignores unrecognized fields"
        spec_ref: "specification.md#2.3"
        level: must
        tags: [serialization, tolerance]
        steps:
          - id: send
            operation: send_message
            params:
              message:
                role: ROLE_USER
                parts:
                  - text: "tck-complete-task with extra fields"
                futureField: "should be ignored"
                extraNested:
                  foo: "bar"
            expect:
              status: 200
              body:
                task:
                  status:
                    state: TASK_STATE_COMPLETED
```

---

## 16. File Organization

The official A2A conformance test suite SHOULD be organized as follows:

```
tests/acts/
├── suite.acts.yaml                # Master file listing all test files
├── discovery.acts.yaml            # CARD-* tests
├── core-operations.acts.yaml      # CORE-SEND/GET/CANCEL/LIST/FAIL-* tests
├── history.acts.yaml              # CORE-HIST-* tests
├── multi-turn.acts.yaml           # CORE-MULTI-*, CORE-CTX-* tests
├── streaming.acts.yaml            # STREAM-* tests
├── polling.acts.yaml              # CORE-EXEC-* tests
├── error-handling.acts.yaml       # CORE-ERR-*, CORE-CAP-*, JSONRPC-ERR-* tests
├── auth-security.acts.yaml        # SEC-* tests
├── version-negotiation.acts.yaml  # VER-* tests
├── wire-format.acts.yaml          # DM-FMT-* tests
├── data-types.acts.yaml           # DM-ART-*, DM-SERIAL-*, DM-EXTRA-* tests
├── push-notifications.acts.yaml   # PUSH-* tests
├── transport-bindings.acts.yaml   # JSONRPC-*, REST-*, GRPC-* binding tests
└── client-parsing.acts.yaml       # CLIENT-* client response tests
```

Test files use the `.acts.yaml` extension so that a runner can discover them without being told
which files in a directory are conformance tests. Each SUT publishes its own `sut-behaviors.yaml`
(§11.1) declaring the `tck-*` prefixes it implements; that file describes an implementation rather
than the suite, so it lives with the implementation, not here.

The `suite.acts.yaml` master file references all test files in the directory:

```yaml
acts_version: "1.0"
spec_version: "1.0"
include:
  - discovery.acts.yaml
  - core-operations.acts.yaml
  - history.acts.yaml
  - multi-turn.acts.yaml
  - streaming.acts.yaml
  - polling.acts.yaml
  - error-handling.acts.yaml
  - auth-security.acts.yaml
  - version-negotiation.acts.yaml
  - wire-format.acts.yaml
  - data-types.acts.yaml
  - push-notifications.acts.yaml
  - transport-bindings.acts.yaml
  - client-parsing.acts.yaml
```

---

## 17. Versioning

The ACTS format itself is versioned independently of the A2A protocol. The `acts_version` field in each document identifies the format version. The `spec_version` field identifies which A2A protocol version the tests target.

When the ACTS format evolves:

- **Patch** (e.g., 1.0.1): Clarifications, typo fixes. No structural changes.
- **Minor** (e.g., 1.1): New optional fields, new assertion operators. Backward-compatible.
- **Major** (e.g., 2.0): Breaking changes to the format structure.

Runners MUST reject documents with an `acts_version` major version they do not support.

---

## Appendix A: Full CDDL Grammar

This appendix consolidates all CDDL definitions from the specification into a single grammar.

```cddl
; ── Document ──────────────────────────────────────────────────────
acts-document = {
  acts_version: text,
  spec_version: text,
  ? spec_ref: text,
  ? metadata: metadata,
  ? variables: { * text => text },
  ? include: [+ text],             ; For suite.yaml: list of files to include
  ? suites: [+ suite]              ; At least one of include or suites MUST be present
}

metadata = {
  ? title: text,
  ? description: text,
  ? authors: [+ text],
  ? license: text
}

; ── Suite ─────────────────────────────────────────────────────────
suite = {
  id: text,
  name: text,
  ? description: text,
  ? tags: [+ text],
  tests: [+ test]
}

; ── Test ──────────────────────────────────────────────────────────
test = {
  id: text,
  name: text,
  ? description: text,
  ? spec_ref: text,
  level: conformance-level,
  ? tags: [+ text],
  ? transport: [+ transport-binding],
  ? preconditions: preconditions,
  ? requires_behaviors: [+ text],  ; SUT behavior prefixes this test depends on
  ? origin: text,
  ? runner_requirements: [+ runner-requirement],
  steps: [+ step],
  ? assertions: [+ named-assertion]
}

conformance-level = "must" / "should" / "may"
transport-binding = "jsonrpc" / "grpc" / "rest"

runner-requirement =
  "webhook_endpoint" /
  "concurrent_streams" /
  "stream_disconnect" /
  "auth_credentials" /
  "header_inspection" /
  "fresh_connection"

preconditions = {
  ? capabilities: { * text => any },
  ? authentication: bool,
  ? skills: [+ { id: text }],
  ? transport: [+ transport-binding],
  ? extensions: [+ text],
  ? description: text
}

; ── Steps ─────────────────────────────────────────────────────────
step = server-step / client-step / webhook-step / assertion-step / raw-step

server-step = {
  id: text,
  ? description: text,
  ? fresh_connection: bool,
  operation: abstract-operation,
  params: request-params,
  ? expect: expect-block,
  ? expect_error: expect-error,
  ? expect_stream: expect-stream,
  ? capture: { + text => text },
  ? assertions: [+ named-assertion],
  ? repeat: repeat-config,
  ? delay_ms: int
}

client-step = {
  id: text,
  ? description: text,
  client_response: client-response,
  expect_parsed: { * text => assertion },
  ? assertions: [+ named-assertion]
}

client-response = {
  operation: abstract-operation,
  wire_payload: any
}

assertion-step = {
  id: text,
  ? description: text,
  assertion: inline-assertion
}

raw-step = {
  id: text,
  ? description: text,
  raw: {
    method: "GET" / "POST" / "PUT" / "DELETE",
    path: text,
    ? headers: { * text => text },
    ? body: any,
    ? body_raw: text
  },
  ? expect: expect-block,
  ? expect_error: expect-error,
  ? expect_stream: expect-stream,
  ? capture: { + text => text },
  ? assertions: [+ named-assertion]
}

; ── Operations ────────────────────────────────────────────────────
abstract-operation =
  "send_message" /
  "send_streaming_message" /
  "get_task" /
  "list_tasks" /
  "cancel_task" /
  "subscribe_to_task" /
  "get_agent_card" /
  "get_extended_agent_card" /
  "create_push_config" /
  "get_push_config" /
  "list_push_configs" /
  "delete_push_config"

; ── Params ────────────────────────────────────────────────────────
request-params = {
  ? message: {
      role: text,
      parts: [+ part],
      ? messageId: text,
      ? taskId: text,
      ? contextId: text,
      * text => any
    },
  ? configuration: {
      ? returnImmediately: bool,
      ? historyLength: int,
      * text => any
    },
  ? id: text,
  ? historyLength: int,
  ? contextId: text,
  ? cursor: text,
  ? pageSize: int,
  ? taskId: text,
  ? url: text,
  ? token: text,
  ? authentication: { scheme: text, ? credentials: text },
  * text => any
}

part = {
  ? text: text,
  ? raw: text,
  ? url: text,
  ? data: any,
  ? filename: text,
  ? mediaType: text,
  ? metadata: { * text => any },
  * text => any
}

; ── Expect ────────────────────────────────────────────────────────
expect-block = {
  ? status: assertion,
  ? headers: { * text => assertion },
  ? body: { * text => assertion }
}

expect-error = {
  ? error_type: a2a-error-type,
  ? message: assertion,
  ? details: assertion
}

a2a-error-type = a2a-specific-error / jsonrpc-standard-error

a2a-specific-error =
  "TaskNotFoundError" /
  "TaskNotCancelableError" /
  "PushNotificationNotSupportedError" /
  "UnsupportedOperationError" /
  "ContentTypeNotSupportedError" /
  "InvalidAgentResponseError" /
  "ExtendedAgentCardNotConfiguredError" /
  "ExtensionSupportRequiredError" /
  "VersionNotSupportedError"

jsonrpc-standard-error =
  "JSONParseError" /
  "InvalidRequestError" /
  "MethodNotFoundError" /
  "InvalidParamsError" /
  "InternalError"

; ── Streaming ─────────────────────────────────────────────────────
expect-stream = {
  stream-assertions,
  ? timeout_ms: int,
  ? streams: [+ stream-plan]
}

stream-assertions = (
  ? min_count: int,
  ? max_count: int,
  ? ordering: ordering-rule,
  ? events: [+ event-assertion],
  ? final_event: { * text => assertion },
  ? each_event: { * text => assertion }
)

stream-plan = {
  stream-assertions,
  ? description: text,
  ? disconnect_after: int
}

ordering-rule = "monotonic_state"

event-assertion = {
  ? description: text,
  ? match: "exact_position" / "any_position",
  ? index: int,
  ? status_update: { * text => assertion },
  ? artifact_update: { * text => assertion },
  ? task: { * text => assertion },
  ? message: { * text => assertion },
  * text => assertion
}

; ── Assertions ────────────────────────────────────────────────────
assertion = exact-match / assertion-object

exact-match = text / int / float / bool / null

assertion-object = {
  ? type: "string" / "number" / "boolean" / "array" / "object" / "null",
  ? exists: true,
  ? absent: true,
  ? contains: text,
  ? matches: text,
  ? starts_with: text,
  ? ends_with: text,
  ? gte: number,
  ? lte: number,
  ? gt: number,
  ? lt: number,
  ? count: int,
  ? count_gte: int,
  ? count_lte: int,
  ? items: { * text => assertion } / [+ { * text => assertion }],
  ? one_of: [+ (any / assertion)],
  ? all_of: [+ assertion],
  ? any_of: [+ assertion],
  ? not: assertion
}

number = int / float

; ── Collection Assertions ─────────────────────────────────────────
inline-assertion = {
  source: text,
  ? any: collection-match,
  ? all: collection-match,
  ? none: collection-match
}

named-assertion = {
  ? id: text,
  ? description: text,
  source: text,
  ? path: text,
  ? match: assertion,
  ? any: collection-match,
  ? all: collection-match,
  ? none: collection-match
}

collection-match = {
  path: text,
  match: { * text => assertion }
}

; ── Polling ───────────────────────────────────────────────────────
repeat-config = {
  until: text,
  ? max_attempts: int,
  ? delay_ms: int,
  ? backoff: "none" / "linear" / "exponential"
}

; ── SUT Behaviors ─────────────────────────────────────────────────
sut-behaviors = {
  acts_version: text,
  behaviors: [+ behavior]
}

behavior = {
  prefix: text,
  description: text,
  ? response_type: "task" / "message",
  ? terminal_state: text,
  ? artifacts: [+ artifact-spec],
  ? delay_ms: int,
  ? streaming: bool
}

artifact-spec = {
  ? text: text,
  ? data: any,
  ? raw: text,
  ? url: text,
  ? filename: text,
  ? mediaType: text
}

; ── Report Format ─────────────────────────────────────────────────
acts-report = {
  acts_version: text,
  spec_version: text,
  generated_at: text,
  sdk: sdk-info,
  transport: transport-binding,
  ? environment: { * text => text },
  summary: summary,
  suites: [+ suite-result]
}

sdk-info = {
  name: text,
  version: text,
  language: text,
  ? repository: text
}

summary = {
  total: int,
  passed: int,
  failed: int,
  skipped: int,
  errors: int,
  duration_ms: int,
  by_level: {
    must: level-summary,
    should: level-summary,
    may: level-summary
  }
}

level-summary = {
  total: int,
  passed: int,
  failed: int,
  skipped: int,
  errors: int
}

suite-result = {
  id: text,
  name: text,
  tests: [+ test-result]
}

test-result = {
  id: text,
  name: text,
  level: "must" / "should" / "may",
  result: "pass" / "fail" / "skip" / "error",
  duration_ms: int,
  ? skip_reason: text,
  ? failure: failure-detail,
  ? steps: [+ step-result]
}

failure-detail = {
  message: text,
  ? step_id: text,
  ? expected: text,
  ? actual: text,
  ? assertion_path: text
}

step-result = {
  id: text,
  result: "pass" / "fail" / "skip" / "error",
  duration_ms: int,
  ? failure: failure-detail
}
```

---

## Appendix B: Existing Requirement ID Inventory

The following requirement IDs are carried forward from existing conformance testing efforts (primarily the A2A TCK). New tests SHOULD follow the same naming pattern.

### CORE (Core Operations)
| ID | Description |
|----|-------------|
| CORE-SEND-001 | SendMessage returns a completed task |
| CORE-SEND-002 | SendMessage to a terminal task returns UnsupportedOperationError |
| CORE-SEND-003 | ContentTypeNotSupportedError detected by SDK |
| CORE-GET-001 | GetTask returns the current state of an existing task |
| CORE-CANCEL-001 | CancelTask returns the task with updated state |
| CORE-CANCEL-002 | CancelTask on a terminal task returns TaskNotCancelableError |
| CORE-MULTI-001 | Multi-turn conversation with INPUT_REQUIRED |
| CORE-MULTI-005 | SendMessage with only taskId infers contextId |
| CORE-MULTI-006 | SendMessage with taskId + wrong contextId returns error |
| CORE-EXEC-001 | Long-running task with returnImmediately and polling |
| CORE-ERR-001 | Server returns appropriate errors with actionable info |
| CORE-ERR-002 | Server validates input parameters |
| CORE-CAP-001 | Push operations return error when not supported |
| CORE-CAP-002 | Streaming operations return error when not supported |
| CORE-CAP-003 | Extended agent card returns error when not supported |
| CORE-CAP-004 | Required extension missing returns error |
| CORE-HIST-001 | GetTask with historyLength=0 returns no history |
| CORE-HIST-002 | GetTask history count ≤ historyLength |
| CORE-HIST-003 | SendMessage with historyLength=0 returns no history |
| CORE-HIST-004 | GetTask with historyLength>0 may return persisted messages |
| CORE-HIST-005 | History messages in chronological order |
| CORE-HIST-006 | History content matches exchanged messages |

### STREAM (Streaming)
| ID | Description |
|----|-------------|
| STREAM-ORDER-001 | Task states never regress; last event is terminal |
| STREAM-ORDER-002 | Events broadcast to all active streams |
| STREAM-ORDER-003 | Each stream receives same events in same order |
| STREAM-ORDER-004 | Closing one stream does not affect others |
| STREAM-SUB-001 | First SubscribeToTask event contains a Task |
| STREAM-SUB-002 | SubscribeToTask stream closes at terminal state |
| STREAM-SUB-003 | SubscribeToTask on terminal task returns error |
| STREAM-SUB-004 | SubscribeToTask on nonexistent task returns TaskNotFoundError |

### CARD (Agent Card Discovery)
| ID | Description |
|----|-------------|
| CARD-DISC-001 | Agent card is retrievable |
| CARD-STRUCT-001 | AgentCard contains required fields |
| CARD-PROTO-001 | supportedInterfaces is non-empty |
| CARD-PROTO-002 | Each interface validates against AgentInterface schema |
| CARD-CACHE-001 | Agent Card includes Cache-Control header |
| CARD-CACHE-002 | Agent Card includes ETag header |
| CARD-CACHE-003 | Agent Card may include Last-Modified header |

### DM (Data Model & Serialization)
| ID | Description |
|----|-------------|
| DM-TASK-001 | Task has required fields (id, status) |
| DM-MSG-001 | Message has required fields (role, parts, messageId) |
| DM-PART-001 | Part oneof semantics |
| DM-ART-001 | Artifact has required fields |
| DM-STATUS-001 | TaskStatus.state field present |
| DM-SERIAL-001 | JSON uses camelCase field names |
| DM-SERIAL-002 | Enum values are strings, not integers |
| DM-SERIAL-003 | Timestamps use ISO 8601 with Z suffix |
| DM-SERIAL-005 | Implementations ignore unrecognized fields |

### PUSH (Push Notifications)
| ID | Description |
|----|-------------|
| PUSH-CREATE-001 | CreatePushNotificationConfig returns the config |
| PUSH-CREATE-002 | Config persists and can be retrieved |
| PUSH-GET-001 | GetPushNotificationConfig returns details |
| PUSH-GET-002 | GetPushNotificationConfig with nonexistent ID errors |
| PUSH-LIST-001 | ListPushNotificationConfigs includes created config |
| PUSH-DEL-001 | DeletePushNotificationConfig removes config |
| PUSH-DEL-002 | Deleting already-deleted config is idempotent |
| PUSH-DELIVER-001 | Agent includes auth credentials in webhook |
| PUSH-DELIVER-002 | Agent attempts delivery at least once |
| PUSH-DELIVER-003 | Webhook payload uses StreamResponse format |

### JSONRPC (JSON-RPC Binding)
| ID | Description |
|----|-------------|
| JSONRPC-FMT-001 | Response conforms to JSON-RPC 2.0 |
| JSONRPC-FMT-002 | Content-Type is application/json |
| JSONRPC-SVC-001 | Method names match spec |
| JSONRPC-SVC-002 | Service parameters in HTTP headers |
| JSONRPC-SSE-001 | SSE events are JSON-RPC 2.0 responses |
| JSONRPC-SSE-002 | Error types map to correct JSON-RPC codes |
| JSONRPC-ERR-001 | Error object has code, message, optional data |
| JSONRPC-ERR-002 | A2A errors use codes -32001 to -32099 |
| JSONRPC-ERR-003 | Errors include ErrorInfo in data array |

### GRPC (gRPC Binding)
| ID | Description |
|----|-------------|
| GRPC-SVC-001 | A2AService responds and validates against proto |
| GRPC-SVC-002 | Uses Protocol Buffers v3 |
| GRPC-META-001 | Service parameters in gRPC metadata |
| GRPC-ERR-001 | Errors include ErrorInfo in status details |
| GRPC-ERR-002 | Errors map to correct gRPC status codes |
| GRPC-ERR-003 | Streaming uses server streaming RPCs |

### VER (Version Negotiation)
| ID | Description |
|----|-------------|
| VER-SERVER-002 | Unsupported A2A-Version returns VersionNotSupportedError |
| VER-SERVER-003 | Empty A2A-Version treated as 0.3 |

### BIND (Protocol Binding)
| ID | Description |
|----|-------------|
| BIND-FIELD-001 | All supported protocols declared in AgentCard |
