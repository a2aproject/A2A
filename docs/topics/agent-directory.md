# A2A Agent Directory & Discovery Finder

This page combines two ways to find Agent2Agent (A2A) agents, clients, and framework integrations:

1. **Live ARD Agent Finder:** Search live [Agentic Resource Discovery (ARD)](https://agenticresourcediscovery.org/) registries directly from this page, or run CLI queries against federated catalogs.
2. **Curated Directory:** Browse verified public Agent Cards, major enterprise A2A platforms, A2A clients and bridges, and native coding-framework integrations.

*Last verified: 2026-12-09.*

!!! info "Discoverability Only"
    Entries outside the [`a2aproject`](https://github.com/a2aproject) GitHub organization are hosted and maintained by their respective organizations or communities. Listing an entry here helps developers find working A2A implementations and does **not** imply Technical Steering Committee (TSC) endorsement, security review, or maintenance by `a2aproject`.

## Live ARD Agent Finder

[Agentic Resource Discovery (ARD)](https://agenticresourcediscovery.org/) is an open, federated discovery protocol for finding A2A agents, MCP servers, and agent skills at runtime. Use the finder below to query live, browser-accessible ARD registries in real time.

<div class="ard-finder" data-ard-finder>
  <form class="ard-finder__form" data-ard-form>
    <label class="ard-finder__label" for="ard-finder-registry">Registry</label>
    <select id="ard-finder-registry" class="ard-finder__select" data-ard-registry>
      <option value="ora-a2a">Ora Directory — Verified A2A Agent Cards</option>
      <option value="ora-search">Ora Directory — Semantic ARD Search</option>
      <option value="hf-discover">Hugging Face Discover — ARD Search</option>
    </select>
    <label class="ard-finder__label" for="ard-finder-query">Search query</label>
    <input
      id="ard-finder-query"
      class="ard-finder__input"
      type="search"
      placeholder="Filter A2A cards or search by task (e.g., research, coding, commerce)..."
      data-ard-query
    />
    <button class="md-button md-button--primary ard-finder__submit" type="submit" data-ard-submit>
      Search
    </button>
  </form>

  <div class="ard-finder__presets" role="group" aria-label="Quick searches">
    <button type="button" class="ard-finder__chip" data-ard-preset-registry="ora-a2a" data-ard-preset-query="">
      Browse A2A Agent Cards (Ora)
    </button>
    <button type="button" class="ard-finder__chip" data-ard-preset-registry="ora-search" data-ard-preset-query="coding agent">
      Ora: coding agent
    </button>
    <button type="button" class="ard-finder__chip" data-ard-preset-registry="hf-discover" data-ard-preset-query="a2a agent">
      HF Discover: a2a agent
    </button>
  </div>

  <div class="ard-finder__status" data-ard-status aria-live="polite">
    Choose a registry and click <strong>Search</strong> to query live ARD endpoints.
  </div>
  <div class="ard-finder__results" data-ard-results></div>
</div>

### CLI & MCP ARD Registries

Several major ARD registries serve HTTP APIs and MCP endpoints for CLI and agent clients (without browser CORS headers):

| Registry | Maintainer | Endpoint & Catalog | Quick CLI Query |
| :--- | :--- | :--- | :--- |
| **GitHub Agent Finder** | GitHub / Microsoft | `https://agentfinder.github.com/api/v1/search` · MCP: `https://agentfinder.github.com/api/v1/mcp` · [Catalog repo](https://github.com/github/agentfinder-catalog) | `curl -sS -X POST https://agentfinder.github.com/api/v1/search -H 'content-type: application/json' -d '{"query":"a2a"}'` |
| **Cisco AI Catalog (AGNTCY)** | Cisco Outshift | `https://ai-catalog.outshift.io` · [AGNTCY Agent Directory](https://github.com/agntcy/dir) | `curl -sS 'https://ai-catalog.outshift.io/v1/agents?filter=type%3Dapplication%2Fa2a-agent-card%2Bjson'` |
| **Desvela ARD Registry** | Desvela | `https://registry.desvela.dev/search` · [Web Census](https://desvela.ai/census/) | `curl -sS -X POST https://registry.desvela.dev/search -H 'content-type: application/json' -d '{"query":{"text":"a2a agent"},"pageSize":5}'` |
| **Hugging Face Discover** | Hugging Face | `https://huggingface-hf-discover.hf.space/search` · [hf-discover](https://github.com/huggingface/hf-discover) | `hf discover search "a2a agent" --json` |
| **Ora Directory** | Ora | `https://ora.ai/api/ard/agents` · [ora.directory](https://ora.directory) | `curl -sS -G https://ora.ai/api/ard/agents --data-urlencode "filter=type = 'application/a2a-agent-card+json'"` |

For additional self-hosted and federated implementations (including SAP Agent Gateway, GoDaddy ANS Finder, and MCP Gateway Registry), see the [ARD Reference Implementations](https://agenticresourcediscovery.org/ref_implementations/).

---

## Filter the Curated Directory

<div class="directory-filter" data-directory-filter>
  <label class="directory-filter__label" for="directory-filter-input">Filter curated tables</label>
  <input
    id="directory-filter-input"
    class="directory-filter__input"
    type="search"
    placeholder="Filter agents, platforms, clients, and frameworks by name, language, or keyword..."
    data-directory-filter-input
  />
  <span class="directory-filter__count" data-directory-filter-count aria-live="polite"></span>
</div>

## Public A2A Agents & Enterprise Services

This section focuses on verified, publicly reachable Agent Cards and documented enterprise A2A platforms from established providers. It excludes unverified promotional listings and marketing-only pages.

### Publicly Accessible Agent Cards

These endpoints serve live A2A Agent Card JSON documents that you can inspect directly with `curl`, [A2A Inspector](https://github.com/a2aproject/a2a-inspector), or [`a2a card <url>`](https://github.com/a2aproject/a2a-cli).

| Agent | Provider | Version & Auth | Summary & Agent Card |
| :--- | :--- | :--- | :--- |
| **AgentBin Spec Agent** | Microsoft ([`darrelmiller/agentbin`](https://github.com/darrelmiller/agentbin)) | `v1.0` · None | Public A2A v1.0 test bed with 8 skills covering stateless messages, task lifecycle, failure, cancellation, multi-turn input, SSE streaming, long-running tasks, and mixed data types. [Agent Card JSON](https://agentbin.greensmoke-1163cb63.eastus.azurecontainerapps.io/spec/.well-known/agent-card.json) · [Compatibility Dashboard](https://darrelmiller.github.io/agentbin/) |
| **AgentBin Echo Agent** | Microsoft ([`darrelmiller/agentbin`](https://github.com/darrelmiller/agentbin)) | `v1.0` · None | Minimal message-only echo agent for smoke-testing A2A v1.0 client connectivity. [Agent Card JSON](https://agentbin.greensmoke-1163cb63.eastus.azurecontainerapps.io/echo/.well-known/agent-card.json) |
| **AgentBin Spec Agent (v0.3)** | Microsoft ([`darrelmiller/agentbin`](https://github.com/darrelmiller/agentbin)) | `v0.3` · None | Public A2A v0.3 test agent for verifying SDK backward compatibility. [Agent Card JSON](https://agentbin.greensmoke-1163cb63.eastus.azurecontainerapps.io/spec03/.well-known/agent-card.json) |
| **Atlassian Rovo (A2A Gateway)** | Atlassian | `v0.3` · OAuth 2.0 (PKCE) | Publicly discoverable Agent Card for Atlassian's cloud-hosted Rovo A2A Gateway (Jira and Confluence search and workspace actions; OAuth 2.0 required to invoke). [Agent Card JSON](https://a2a.atlassian.com/.well-known/agent.json) |

### Enterprise & Cloud Platform A2A Services

These major platforms expose tenant-scoped or authenticated A2A agent endpoints and gateways with official documentation.

| Platform | Provider | Access Model | Summary & Documentation |
| :--- | :--- | :--- | :--- |
| **Amazon Bedrock AgentCore** | AWS | IAM / OAuth 2.0 (tenant-scoped) | Managed runtime and gateway for hosting and invoking A2A servers with Agent Card discovery and JSON-RPC 2.0 contracts. [Documentation](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-a2a.html) |
| **Azure AI Foundry & Copilot Studio** | Microsoft | Microsoft Entra ID / OAuth 2.0 | Hosted enterprise agent services supporting inbound and outbound A2A connections with user-context auth propagation. [Azure AI Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent) · [Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-agent-agent-to-agent) |
| **Box AI Agents** | Box | OAuth 2.0 / JWT | Exposes Box AI agents over A2A so external platforms can query and synthesize enterprise content. [Documentation](https://developer.box.com/guides/box-ai/ai-agents) |
| **Cisco AI Catalog & AGNTCY** | Cisco Outshift | Public catalog / DID-verified | ARD-compliant AI Catalog and open-source AGNTCY Agent Directory indexing A2A Agent Cards with verifiable trust manifests. [AI Catalog](https://ai-catalog.outshift.io) · [`agntcy/dir`](https://github.com/agntcy/dir) |
| **IBM watsonx Orchestrate & Agent Stack** | IBM | Enterprise auth / Self-hosted | Enterprise multi-agent orchestration and open-source BeeAI Agent Stack platform with native A2A interoperability. [watsonx Orchestrate](https://www.ibm.com/products/watsonx-orchestrate) · [`i-am-bee/agentstack`](https://github.com/i-am-bee/agentstack) |
| **MuleSoft A2A Connector** | Salesforce / MuleSoft | Anypoint / OAuth 2.0 | Official Anypoint connector for publishing and consuming A2A agents inside enterprise integration workflows. [Documentation](https://docs.mulesoft.com/a2a-connector/latest/) |
| **SAP Agent Gateway & Joule** | SAP | SAP Cloud Identity Services (OAuth 2.0) | Production A2A and ARD (`/.well-known/ard.json`) gateway connecting SAP line-of-business agents with external A2A clients. [Reference Architecture](https://architecture.learning.sap.com/docs/ref-arch/c9a3f8) |
| **ServiceNow AI Agent Fabric** | ServiceNow | OAuth 2.0 / Machine Identity | Now Assist A2A interoperability for delegating workflows to and from external agents, plus open-source CLI and inspector utilities. [`ServiceNow/sn-a2a`](https://github.com/ServiceNow/sn-a2a) |
| **Vertex AI Agent Engine & Gemini platform** | Google Cloud | GCP IAM / OAuth 2.0 | Managed runtime, discovery, and cross-agent orchestration for A2A agents on Google Cloud. [Documentation](https://docs.cloud.google.com/gemini-enterprise-agent-platform/scale) |

---

## A2A Clients & Bridges

Clients, CLIs, web inspectors, and protocol bridges for discovering, testing, and connecting to A2A agents.

| Client / Tool | Maintainer | Category | Summary |
| :--- | :--- | :--- | :--- |
| **[`a2a-cli`](https://github.com/a2aproject/a2a-cli)** | `a2aproject` | CLI Client | Official Go command-line client for fetching Agent Cards (`a2a card`), sending messages, streaming SSE updates, and managing tasks. Includes an Agent Skill and Agent Plugin. |
| **[`a2a-serve`](https://github.com/a2aproject/a2a-serve)** | `a2aproject` | Coding-Agent Server & Bridge | Runs ACP coding agents (such as Claude Code or OpenCode) in sandboxes and exposes them over A2A, Tailscale, Agent Mesh relays, or messengers. |
| **[AgentBridge](https://github.com/a2aproject/agentbridge)** | `a2aproject` | Interconnect CLI & Runtime | Rust CLI and runtime that wraps terminal coding agents (Claude Code, Copilot, Codex, Cursor Agent, Goose, OpenCode) as DID-signed A2A peers over SLIMRPC, gRPC, JSON-RPC, or HTTP+JSON. |
| **[A2A Inspector](https://github.com/a2aproject/a2a-inspector)** | `a2aproject` | Web Validation UI | Official web-based debugging tool for inspecting Agent Cards, validating spec compliance, and viewing live JSON-RPC and SSE traffic. |
| **[A2A Gateway](https://github.com/a2aproject/a2a-gateway)** | `a2aproject` | Channel Gateway | Official gateway connecting A2A agents to external communication channels. |
| **[A2A TCK](https://github.com/a2aproject/a2a-tck)** | `a2aproject` | Conformance Test Client | Official Technology Compatibility Kit for running automated protocol compliance tests against A2A servers. |
| **[Gemini CLI](https://github.com/google-gemini/gemini-cli/blob/main/docs/core/remote-agents.md)** | Community (`google-gemini`) | Terminal Coding Agent | Supports declarative A2A remote subagents (`kind: remote`, `agent_card_url`) in `.gemini/agents/*.md`. *Community-supported (no longer actively Google-supported).* |
| **[Agent Stack (BeeAI) UI](https://github.com/i-am-bee/agentstack)** | Linux Foundation AI & Data | Web UI & Platform | Open-source platform and web client for discovering, running, and chatting with A2A agents, including trajectory, citation, and form UI extensions. |
| **[`a2abridge`](https://github.com/darrelmiller/a2abridge)** | Darrel Miller | MCP-to-A2A Bridge | MCP server that exposes remote A2A agents as tools for any MCP-compatible client. |
| **[`sn-a2a`](https://github.com/ServiceNow/sn-a2a)** | ServiceNow | CLI & Inspector Utilities | Open-source client scripts and web inspector utilities for interacting with A2A servers and ServiceNow AI Agent Fabric. |

!!! note "Goose (`aaif-goose/goose`)"
    [Goose](https://github.com/aaif-goose/goose) can already join A2A networks today through **[AgentBridge](https://github.com/a2aproject/agentbridge)**. Native A2A server and remote-agent client support inside Goose is tracked in [`aaif-goose/goose#13388`](https://github.com/aaif-goose/goose/issues/13388).

---

## Native Integrations in Coding Frameworks

Agent and application frameworks with built-in A2A support, official extensions, or maintained serving adapters. Entries are ordered alphabetically.

| Framework | Language(s) | Integration | Summary & Documentation |
| :--- | :--- | :--- | :--- |
| **[AG2](https://docs.ag2.ai/latest/docs/user-guide/a2a/)** | Python | Native | Multi-agent orchestration framework with built-in A2A server exposure and remote agent client support. |
| **[Agent Development Kit (ADK)](https://adk.dev/a2a/)** | Python, Go, Java, TypeScript | Native | Google's code-first agent toolkit with native `to_a2a()` server publishing and `RemoteA2aAgent` client consumption. |
| **[AgentScope](https://doc.agentscope.io/tutorial/task_a2a.html)** | Python | Native | Multi-agent framework with built-in A2A protocol support for exposing agents and delegating tasks to remote peers. |
| **[Agno](https://docs.agno.com/agent-os/interfaces/a2a/introduction)** | Python | Native | AgentOS runtime with a first-class A2A interface for serving and calling remote agents. |
| **[any-agent](https://mozilla-ai.github.io/any-agent/serving/)** | Python | Adapter | Mozilla.ai unified serving layer that exposes agents built with Smolagents, OpenAI Agents SDK, LangChain, CrewAI, and others over A2A. |
| **[AutoGen](https://github.com/microsoft/autogen)** | Python, .NET | Adapter / Samples | Microsoft's multi-agent framework with A2A integration samples and a migration path to Microsoft Agent Framework. |
| **[BeeAI Framework](https://framework.beeai.dev/integrations/a2a)** | Python, TypeScript | Native | Linux Foundation AI & Data framework with built-in `A2AAgent` client and A2A server adapters. |
| **[CopilotKit](https://github.com/CopilotKit/CopilotKit)** | TypeScript, Python | Native | Frontend agentic UI framework bridging AG-UI user interfaces with backend A2A agents. |
| **[CrewAI](https://docs.crewai.com/v1.15.51/en/learn/a2a-agent-delegation)** | Python | Native | Role-based multi-agent orchestration framework with native A2A agent delegation. |
| **[CUGA](https://github.com/cuga-project/cuga-agent/tree/main/docs/examples/a2a_two_cuga)** | Python | Native | IBM Research configurable generalist agent with multi-agent A2A collaboration examples. |
| **[Dapr Agents](https://github.com/dapr/dapr-agents)** | Python, .NET | Adapter | CNCF actor-based durable agent runtime integrating workflow state and pub/sub with A2A interoperability. |
| **[Eino](https://github.com/cloudwego/eino)** | Go | Adapter | CloudWeGo Go LLM and agent application framework with A2A ecosystem integration. |
| **[Embabel](https://github.com/embabel/embabel-agent)** | Java, Kotlin | Native | JVM agent framework built on Spring with A2A agent interoperability support. |
| **[FastA2A](https://github.com/datalayer/fasta2a)** | Python | Native | Lightweight ASGI library (used by Pydantic AI) for exposing Python agents as A2A servers. |
| **[Genkit](https://genkit.dev/)** | TypeScript, Go, Python | Adapter | Open-source AI application framework for building agentic workflows compatible with A2A and MCP. |
| **[Hector](https://github.com/verikod/hector)** | Go | Native | Go multi-agent framework with built-in A2A protocol support. |
| **[Heym](https://heym.run/docs/reference/a2a)** | Multi | Native | Agent runtime with native A2A reference integration. |
| **[kagent](https://github.com/kagent-dev/kagent)** | Go, Python (Kubernetes) | Native | Kubernetes-native agentic framework that discovers and invokes cluster agents over A2A. |
| **[Koog](https://docs.koog.ai/a2a-protocol-overview/)** | Kotlin (JVM / Multiplatform) | Native | JetBrains' Kotlin agent framework with full native A2A client and server modules. |
| **[LangChain4j](https://docs.langchain4j.dev/tutorials/agents/)** | Java | Native | Java LLM and agent framework with A2A integration in its `langchain4j-agentic` module. |
| **[Langflow](https://github.com/langflow-ai/langflow)** | Python | Native | Visual low-code agent builder that publishes flows as A2A servers and consumes remote A2A agents. |
| **[LangGraph](https://docs.langchain.com/langsmith/server-a2a)** | Python, TypeScript | Native | LangChain's stateful graph agent framework with built-in A2A server endpoints and client workflows. |
| **[LiteLLM](https://docs.litellm.ai/docs/a2a)** | Python | Native | Unified LLM proxy and gateway with native A2A agent routing and authentication. |
| **[LlamaIndex](https://github.com/run-llama/llama_index)** | Python, TypeScript | Adapter / Samples | Data-centric agent and workflow framework with A2A server and client integration samples. |
| **[Mastra](https://github.com/mastra-ai/mastra)** | TypeScript | Native | TypeScript AI agent framework with built-in A2A server endpoints and client support. |
| **[Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)** | .NET, Python | Native | Microsoft's unified agent SDK with native `A2AAgent` and `A2ACardResolver` components. |
| **[Noorle](https://noorle.com/docs/reference/a2a/overview)** | Multi | Native | Agent platform with built-in A2A endpoint integration. |
| **[Pydantic AI](https://pydantic.dev/docs/ai/overview/)** | Python | Native | Type-safe Python agent framework with built-in A2A server support via FastA2A. |
| **[Quilzo](https://quilzo.github.io/a2a/)** | Multi | Native | Agent framework with native A2A protocol support. |
| **[Semantic Kernel](https://github.com/microsoft/semantic-kernel)** | .NET, Python, Java | Native | Microsoft enterprise AI orchestration SDK with A2A agent connectivity. |
| **[Slide (Tyler)](https://slide.mintlify.app/guides/a2a-integration)** | Python | Native | Agent framework with built-in A2A integration. |
| **[Spring AI A2A](https://github.com/spring-ai-community/spring-ai-a2a)** | Java | Extension | Spring AI Community module for exposing and invoking Spring AI agents over A2A. |
| **[Strands Agents](https://strandsagents.com/latest/documentation/docs/user-guide/concepts/multi-agent/agent-to-agent/)** | Python, TypeScript | Native | AWS model-driven agent SDK with built-in A2A multi-agent delegation. |

For official language SDKs (Python, Go, Java, JavaScript/TypeScript, C#/.NET, and Rust), see the [A2A SDK Overview](../sdk/index.md). For community-maintained SDKs in additional languages, see [Community SDKs](../community.md#community-sdks).

---

## Adding or Updating an Entry

To propose an addition, update, or removal, open a pull request against `docs/topics/agent-directory.md`:

- **Public A2A Agents:** Must serve a live, valid `/.well-known/agent-card.json` (or `/.well-known/agent.json`) over HTTPS, represent a real documented service rather than a placeholder or marketing page, and pass [A2A Inspector](https://github.com/a2aproject/a2a-inspector) or `a2a card` validation.
- **Enterprise Platforms, Clients, and Frameworks:** Must link to live public documentation or an open-source repository showing working A2A integration.
- **Maintenance:** Entries with dead links, unreachable Agent Cards, or archived repositories may be removed during periodic reviews.
