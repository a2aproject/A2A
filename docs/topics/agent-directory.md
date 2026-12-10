# A2A Agent Directory & Discovery Finder

Find Agent2Agent (A2A) agents, Agent Skills, clients, and framework integrations in two ways:

1. **Live ARD Agent Finder:** Search this site's [ARD manifest](../../ard.json) (curated Agent Cards and official A2A Agent Skills) or query federated [Agentic Resource Discovery (ARD)](https://agenticresourcediscovery.org/) registries live.
2. **Curated Directory:** Browse verified public Agent Cards, major A2A platforms, A2A clients and bridges, and native coding-framework integrations.

*Last verified: 2026-12-09.*

!!! info "Discoverability Only"
    Entries outside the [`a2aproject`](https://github.com/a2aproject) GitHub organization are hosted and maintained by their respective organizations or communities. Listing an entry here helps developers find working A2A implementations and does **not** imply Technical Steering Committee (TSC) endorsement, security review, or maintenance by `a2aproject`.

## Live ARD Agent Finder

[Agentic Resource Discovery (ARD)](https://agenticresourcediscovery.org/) is an open, federated protocol for discovering A2A agents, MCP servers, and agent skills at runtime. Every public Agent Card and official A2A Agent Skill on this page is also published in this site's [ARD JSON manifest](../../ard.json) so ARD clients can index and search them directly.

<div class="ard-finder" data-ard-finder data-ard-url="../../ard.json">
  <form class="ard-finder__form" data-ard-form>
    <label class="ard-finder__label" for="ard-finder-registry">Registry</label>
    <select id="ard-finder-registry" class="ard-finder__select" data-ard-registry>
      <option value="a2a-curated">A2A Curated Catalog (ard.json — Cards &amp; Skills)</option>
      <option value="a2a-curated-cards">A2A Curated Catalog — Agent Cards only</option>
      <option value="a2a-curated-skills">A2A Curated Catalog — A2A Skills only</option>
      <option value="ora-a2a">Ora Directory — Verified A2A Agent Cards</option>
      <option value="ora-search">Ora Directory — Semantic ARD Search</option>
      <option value="hf-discover">Hugging Face Discover — ARD Search</option>
    </select>
    <label class="ard-finder__label" for="ard-finder-query">Search query</label>
    <input
      id="ard-finder-query"
      class="ard-finder__input"
      type="search"
      placeholder="Search curated cards, A2A skills, or live ARD registries..."
      data-ard-query
    />
    <button class="md-button md-button--primary ard-finder__submit" type="submit" data-ard-submit>
      Search
    </button>
  </form>

  <div class="ard-finder__presets" role="group" aria-label="Quick searches">
    <button type="button" class="ard-finder__chip" data-ard-preset-registry="a2a-curated-cards" data-ard-preset-query="">
      A2A Curated: Agent Cards
    </button>
    <button type="button" class="ard-finder__chip" data-ard-preset-registry="a2a-curated-skills" data-ard-preset-query="">
      A2A Curated: Skills
    </button>
    <button type="button" class="ard-finder__chip" data-ard-preset-registry="ora-a2a" data-ard-preset-query="">
      Ora: Live A2A Cards
    </button>
    <button type="button" class="ard-finder__chip" data-ard-preset-registry="hf-discover" data-ard-preset-query="a2a agent">
      HF Discover: a2a agent
    </button>
  </div>

  <div class="ard-finder__status" data-ard-status aria-live="polite">
    Loading curated A2A ARD manifest...
  </div>
  <div class="ard-finder__results" data-ard-results></div>
</div>

### CLI & MCP ARD Registries

Major ARD registries also expose HTTP APIs and MCP endpoints for CLI and agent clients:

| Registry | Maintainer | Endpoint & Catalog | Quick CLI Query |
| :--- | :--- | :--- | :--- |
| **A2A Curated Catalog** | `a2aproject` | [`ard.json`](../../ard.json) | `curl -sS https://a2a-protocol.org/latest/ard.json \| jq '.entries[] \| {displayName, type, url}'` |
| **GitHub Agent Finder** | GitHub / Microsoft | `https://agentfinder.github.com/api/v1/search` · MCP: `https://agentfinder.github.com/api/v1/mcp` · [Catalog](https://github.com/github/agentfinder-catalog) | `curl -sS -X POST https://agentfinder.github.com/api/v1/search -H 'content-type: application/json' -d '{"query":"a2a"}'` |
| **Cisco AI Catalog (AGNTCY)** | Cisco Outshift | `https://ai-catalog.outshift.io` · [`agntcy/dir`](https://github.com/agntcy/dir) | `curl -sS 'https://ai-catalog.outshift.io/v1/agents?filter=type%3Dapplication%2Fa2a-agent-card%2Bjson'` |
| **Desvela ARD Registry** | Desvela | `https://registry.desvela.dev/search` · [Census](https://desvela.ai/census/) | `curl -sS -X POST https://registry.desvela.dev/search -H 'content-type: application/json' -d '{"query":{"text":"a2a agent"},"pageSize":5}'` |
| **Hugging Face Discover** | Hugging Face | `https://huggingface-hf-discover.hf.space/search` · [`hf-discover`](https://github.com/huggingface/hf-discover) | `hf discover search "a2a agent" --json` |
| **Ora Directory** | Ora | `https://ora.ai/api/ard/agents` · [ora.directory](https://ora.directory) | `curl -sS -G https://ora.ai/api/ard/agents --data-urlencode "filter=type = 'application/a2a-agent-card+json'"` |

For additional self-hosted and federated implementations (including SAP Agent Gateway, GoDaddy ANS Finder, and MCP Gateway Registry), see the [ARD Reference Implementations](https://agenticresourcediscovery.org/ref_implementations/).

---

## Curated Public A2A Agents

This is a sample of A2A agents with publicly reachable Agent Cards, alongside major platforms that host private or tenant-scoped A2A endpoints. Inspect any public Agent Card directly with `curl`, [A2A Inspector](https://github.com/a2aproject/a2a-inspector), or [`a2a card <url>`](https://github.com/a2aproject/a2a-cli).

| Agent / Platform | Category | Discovery | Summary |
| :--- | :--- | :--- | :--- |
| **ActiveCampaign** | Enterprise & SaaS | **[Public Agent Card](https://www.activecampaign.com/.well-known/agent-card.json)** (`v0.3`) | Email marketing, CRM, and automation workflows (API key auth). |
| **AgentBin Echo Agent** | Developer & Testing | **[Public Agent Card](https://agentbin.greensmoke-1163cb63.eastus.azurecontainerapps.io/echo/.well-known/agent-card.json)** (`v1.0`) | Minimal unauthenticated echo agent for smoke-testing A2A v1.0 clients. |
| **AgentBin Spec Agent** | Developer & Testing | **[Public Agent Card](https://agentbin.greensmoke-1163cb63.eastus.azurecontainerapps.io/spec/.well-known/agent-card.json)** (`v1.0`) | Unauthenticated v1.0 test bed covering 8 skills (streaming, multi-turn, cancel, errors). [Compatibility Dashboard](https://darrelmiller.github.io/agentbin/) |
| **Amazon Bedrock AgentCore** | Cloud Platform | [Private / Docs](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-a2a.html) | Managed AWS runtime and gateway for A2A servers (IAM / OAuth 2.0). |
| **Atlassian Rovo** | Enterprise & SaaS | **[Public Agent Card](https://a2a.atlassian.com/.well-known/agent.json)** (`v0.3`) | Cloud-hosted A2A gateway for Jira and Confluence workflows (OAuth 2.0 PKCE). |
| **Azure AI Foundry & Copilot Studio** | Cloud Platform | [Private / Docs](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent) · [Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-agent-agent-to-agent) | Managed Microsoft agent services supporting inbound and outbound A2A (Entra ID / OAuth 2.0). |
| **Box AI Agents** | Enterprise & SaaS | [Private / Docs](https://developer.box.com/guides/box-ai/ai-agents) | Exposes Box AI agents over A2A for enterprise content workflows (OAuth 2.0 / JWT). |
| **Cisco AI Catalog & AGNTCY** | Enterprise & SaaS | [Public Catalog](https://ai-catalog.outshift.io) · [`agntcy/dir`](https://github.com/agntcy/dir) | ARD-compliant AI Catalog and AGNTCY directory indexing A2A cards with trust manifests. |
| **Cloudflare Site Agent** | Developer & Data | **[Public Agent Card](https://cloudflare.com/.well-known/agent.json)** | Public agent providing machine-readable site context and page markdown endpoints. |
| **CoinPaprika** | Developer & Data | **[Public Agent Card](https://coinpaprika.com/.well-known/agent-card.json)** | Cryptocurrency market data agent for live prices, tickers, exchanges, and OHLCV. |
| **IBM watsonx Orchestrate & Agent Stack** | Cloud Platform | [Private / Docs](https://www.ibm.com/products/watsonx-orchestrate) · [`agentstack`](https://github.com/i-am-bee/agentstack) | Enterprise agent orchestration and open-source BeeAI Agent Stack with A2A support. |
| **Jerry Insurance** | Consumer & SaaS | **[Public Agent Card](https://jerry.ai/.well-known/agent-card.json)** (`v1.0`) | US auto, home, and renters insurance quote comparison over A2A v1.0 HTTP+JSON. |
| **MuleSoft A2A Connector** | Enterprise & SaaS | [Private / Docs](https://docs.mulesoft.com/a2a-connector/latest/) | Anypoint connector for publishing and calling A2A agents in enterprise flows. |
| **Pydantic (Logfire)** | Developer & Data | **[Public Agent Card](https://pydantic.dev/.well-known/agent-card.json)** (`v0.3`) | Observability agent for querying Logfire telemetry, dashboards, alerts, and feature flags (OAuth 2.0). |
| **SAP Agent Gateway & Joule** | Enterprise & SaaS | [Private / Docs](https://architecture.learning.sap.com/docs/ref-arch/c9a3f8) | Production A2A and ARD (`/.well-known/ard.json`) gateway for SAP agents (OAuth 2.0). |
| **ServiceNow AI Agent Fabric** | Enterprise & SaaS | [Private / Docs](https://github.com/ServiceNow/sn-a2a) | Now Assist A2A interoperability with open-source CLI and inspector utilities. |
| **Stacklok** | Developer & Data | **[Public Agent Card](https://stacklok.com/.well-known/agent-card.json)** | Enterprise MCP and agent security platform Agent Card. |
| **SurrealDB** | Developer & Data | **[Public Agent Card](https://surrealdb.com/.well-known/agent-card.json)** (`v1.0`) | SurrealDB Cloud agent for instance management, SurrealQL queries, and schema inspection. |
| **Vertex AI Agent Engine & Gemini platform** | Cloud Platform | [Private / Docs](https://docs.cloud.google.com/gemini-enterprise-agent-platform/scale) | Managed Google Cloud runtime, discovery, and orchestration for A2A agents (IAM / OAuth 2.0). |

---

## A2A Clients & Bridges

Clients, CLIs, web inspectors, and protocol bridges for discovering, testing, and connecting to A2A agents.

| Client / Tool | Maintainer | Category | Summary |
| :--- | :--- | :--- | :--- |
| **[`a2a-cli`](https://github.com/a2aproject/a2a-cli)** | `a2aproject` | CLI Client | Official Go CLI for fetching Agent Cards (`a2a card`), sending messages, streaming SSE, and managing tasks. Includes an Agent Skill. |
| **[`a2a-serve`](https://github.com/a2aproject/a2a-serve)** | `a2aproject` | Coding-Agent Bridge | Runs ACP coding agents (Claude Code, OpenCode) in sandboxes and exposes them over A2A, Tailscale, Agent Mesh, or messengers. |
| **[AgentBridge](https://github.com/a2aproject/agentbridge)** | `a2aproject` | Interconnect CLI & Runtime | Rust CLI wrapping terminal coding agents (Claude Code, Copilot, Codex, Cursor Agent, Goose, OpenCode) as DID-signed A2A peers. |
| **[A2A Inspector](https://github.com/a2aproject/a2a-inspector)** | `a2aproject` | Web Validation UI | Official browser debugger for inspecting Agent Cards, validating compliance, and viewing live JSON-RPC and SSE traffic. |
| **[A2A Gateway](https://github.com/a2aproject/a2a-gateway)** | `a2aproject` | Channel Gateway | Official gateway connecting A2A agents to external communication channels. |
| **[A2A TCK](https://github.com/a2aproject/a2a-tck)** | `a2aproject` | Conformance Client | Official Technology Compatibility Kit for automated protocol compliance testing. |
| **[Gemini CLI](https://github.com/google-gemini/gemini-cli/blob/main/docs/core/remote-agents.md)** | Community (`google-gemini`) | Terminal Coding Agent | Supports declarative A2A remote subagents (`kind: remote`, `agent_card_url`). *Community-supported (no longer actively Google-supported).* |
| **[Agent Stack (BeeAI) UI](https://github.com/i-am-bee/agentstack)** | Linux Foundation AI & Data | Web UI & Platform | Open-source web client and platform for discovering and running A2A agents with UI extensions. |
| **[`a2abridge`](https://github.com/darrelmiller/a2abridge)** | Community | MCP-to-A2A Bridge | MCP server exposing remote A2A agents as tools for any MCP client. |
| **[`sn-a2a`](https://github.com/ServiceNow/sn-a2a)** | ServiceNow | CLI & Inspector Utilities | Open-source client scripts and inspector utilities for A2A servers and ServiceNow AI Agent Fabric. |

!!! note "Goose (`aaif-goose/goose`)"
    [Goose](https://github.com/aaif-goose/goose) works with A2A networks today through **[AgentBridge](https://github.com/a2aproject/agentbridge)**. Native A2A server and client support inside Goose is tracked in [`aaif-goose/goose#13388`](https://github.com/aaif-goose/goose/issues/13388).

---

## Native Integrations in Coding Frameworks

Agent and application frameworks with built-in A2A support, official extensions, or maintained serving adapters. Entries are ordered alphabetically.

| Framework | Language(s) | Integration | Summary |
| :--- | :--- | :--- | :--- |
| **[AG2](https://docs.ag2.ai/latest/docs/user-guide/a2a/)** | Python | Native | Multi-agent framework with built-in A2A server and remote agent client. |
| **[Agent Development Kit (ADK)](https://adk.dev/a2a/)** | Python, Go, Java, TypeScript | Native | Code-first agent toolkit with native `to_a2a()` server publishing and `RemoteA2aAgent` client. |
| **[AgentScope](https://doc.agentscope.io/tutorial/task_a2a.html)** | Python | Native | Multi-agent framework with built-in A2A exposure and remote task delegation. |
| **[Agno](https://docs.agno.com/agent-os/interfaces/a2a/introduction)** | Python | Native | AgentOS runtime with a first-class A2A interface for serving and calling remote agents. |
| **[any-agent](https://mozilla-ai.github.io/any-agent/serving/)** | Python | Adapter | Mozilla.ai serving layer exposing Smolagents, OpenAI Agents SDK, LangChain, and CrewAI over A2A. |
| **[AutoGen](https://github.com/microsoft/autogen)** | Python, .NET | Adapter / Samples | Multi-agent framework with A2A samples and migration path to Microsoft Agent Framework. |
| **[BeeAI Framework](https://framework.beeai.dev/integrations/a2a)** | Python, TypeScript | Native | Linux Foundation AI & Data framework with built-in `A2AAgent` client and server adapters. |
| **[CopilotKit](https://github.com/CopilotKit/CopilotKit)** | TypeScript, Python | Native | Frontend agentic UI framework bridging AG-UI interfaces with backend A2A agents. |
| **[CrewAI](https://docs.crewai.com/v1.15.51/en/learn/a2a-agent-delegation)** | Python | Native | Role-based multi-agent framework with native A2A agent delegation. |
| **[CUGA](https://github.com/cuga-project/cuga-agent/tree/main/docs/examples/a2a_two_cuga)** | Python | Native | IBM Research configurable generalist agent with multi-agent A2A collaboration. |
| **[Dapr Agents](https://github.com/dapr/dapr-agents)** | Python, .NET | Adapter | CNCF durable actor-based agent runtime integrating workflow state with A2A. |
| **[Eino](https://github.com/cloudwego/eino)** | Go | Adapter | CloudWeGo Go LLM and agent framework with A2A ecosystem integration. |
| **[Embabel](https://github.com/embabel/embabel-agent)** | Java, Kotlin | Native | JVM agent framework built on Spring with A2A interoperability support. |
| **[FastA2A](https://github.com/datalayer/fasta2a)** | Python | Native | Lightweight ASGI library (used by Pydantic AI) for serving Python agents over A2A. |
| **[Genkit](https://genkit.dev/)** | TypeScript, Go, Python | Adapter | Open-source AI framework for agentic workflows compatible with A2A and MCP. |
| **[Hector](https://github.com/verikod/hector)** | Go | Native | Go multi-agent framework with built-in A2A protocol support. |
| **[Heym](https://heym.run/docs/reference/a2a)** | Multi | Native | Agent runtime with native A2A reference integration. |
| **[kagent](https://github.com/kagent-dev/kagent)** | Go, Python (Kubernetes) | Native | Kubernetes-native agentic framework that discovers and invokes cluster agents over A2A. |
| **[Koog](https://docs.koog.ai/a2a-protocol-overview/)** | Kotlin (JVM / Multiplatform) | Native | JetBrains' Kotlin agent framework with native A2A client and server modules. |
| **[LangChain4j](https://docs.langchain4j.dev/tutorials/agents/)** | Java | Native | Java agent framework with A2A support in its `langchain4j-agentic` module. |
| **[Langflow](https://github.com/langflow-ai/langflow)** | Python | Native | Visual agent builder publishing flows as A2A servers and consuming remote A2A agents. |
| **[LangGraph](https://docs.langchain.com/langsmith/server-a2a)** | Python, TypeScript | Native | Stateful graph agent framework with built-in A2A server and client endpoints. |
| **[LiteLLM](https://docs.litellm.ai/docs/a2a)** | Python | Native | Unified LLM proxy and gateway with native A2A agent routing and authentication. |
| **[LlamaIndex](https://github.com/run-llama/llama_index)** | Python, TypeScript | Adapter / Samples | Data-centric agent and workflow framework with A2A integration samples. |
| **[Mastra](https://github.com/mastra-ai/mastra)** | TypeScript | Native | TypeScript AI agent framework with built-in A2A endpoints and client support. |
| **[Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)** | .NET, Python | Native | Unified Microsoft agent SDK with native `A2AAgent` and `A2ACardResolver`. |
| **[Noorle](https://noorle.com/docs/reference/a2a/overview)** | Multi | Native | Agent platform with built-in A2A endpoint integration. |
| **[Pydantic AI](https://pydantic.dev/docs/ai/overview/)** | Python | Native | Type-safe Python agent framework with built-in A2A server support via FastA2A. |
| **[Quilzo](https://quilzo.github.io/a2a/)** | Multi | Native | Agent framework with native A2A protocol support. |
| **[Semantic Kernel](https://github.com/microsoft/semantic-kernel)** | .NET, Python, Java | Native | Enterprise AI orchestration SDK with A2A agent connectivity. |
| **[Slide (Tyler)](https://slide.mintlify.app/guides/a2a-integration)** | Python | Native | Agent framework with built-in A2A integration. |
| **[Spring AI A2A](https://github.com/spring-ai-community/spring-ai-a2a)** | Java | Extension | Spring AI Community module for exposing and invoking Spring AI agents over A2A. |
| **[Strands Agents](https://strandsagents.com/latest/documentation/docs/user-guide/concepts/multi-agent/agent-to-agent/)** | Python, TypeScript | Native | AWS model-driven agent SDK with built-in A2A multi-agent delegation. |

For official language SDKs (Python, Go, Java, JavaScript/TypeScript, C#/.NET, and Rust), see the [A2A SDK Overview](../sdk/index.md). For community-maintained SDKs, see [Community SDKs](../community.md#community-sdks).

---

## Suggesting an Entry

This directory is curated to highlight representative, working A2A implementations rather than serve as an open submission list.

- **Nominate an agent, client, or framework:** Start a thread in [A2A GitHub Discussions](https://github.com/a2aproject/A2A/discussions) with your public Agent Card URL (validated with [A2A Inspector](https://github.com/a2aproject/a2a-inspector) or `a2a card`) or official A2A integration documentation. Maintainers review nominations periodically for inclusion in this page and [`ard.json`](../../ard.json).
- **Publish for open discovery:** Any service can make its agent discoverable across federated registries without waiting for manual curation by hosting `/.well-known/agent-card.json` and an [ARD manifest](https://agenticresourcediscovery.org/) (`/.well-known/ard.json`) on its own domain.
- **Maintenance:** Entries with unreachable Agent Cards, broken documentation links, or archived repositories may be removed during periodic reviews.
