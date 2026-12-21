# A2A Agent Directory & Discovery Finder

Find Agent2Agent (A2A) agents, coding-agent skills (`SKILL.md` instruction packages), clients, and framework integrations in two ways:

1. **Live ARD Agent Finder:** Search this site's [ARD manifest](../ard.json){ data-ard-manifest } (curated Agent Cards and official `a2aproject` coding-agent skills) or query federated [Agentic Resource Discovery (ARD)](https://agenticresourcediscovery.org/) registries live.
2. **Curated Directory:** Browse reachable public Agent Cards, major A2A platforms, A2A clients and bridges, and agent frameworks with A2A support.

*Last verified: 2026-12-20.*

!!! info "Discoverability Only"
    Entries outside the [`a2aproject`](https://github.com/a2aproject) GitHub organization are hosted and maintained by their respective organizations or communities. Listing an entry here helps developers find working A2A implementations and does **not** imply Technical Steering Committee (TSC) endorsement, security review, or maintenance by `a2aproject`.

## Live ARD Agent Finder

[Agentic Resource Discovery (ARD)](https://agenticresourcediscovery.org/) is an open, federated protocol for discovering A2A agents, MCP servers, and coding-agent skills (`SKILL.md` packages for coding assistants, distinct from A2A `AgentSkill` capabilities inside an Agent Card). This page's [curated ARD catalog](../ard.json) indexes both the public Agent Cards below (`metadata.publisherUrl` identifies each external publisher) and official `a2aproject` coding-agent skills for this Finder. Automated ARD registries should ingest `https://a2a-protocol.org/.well-known/ard.json`, which publishes only first-party `a2aproject` entries.

<div class="ard-finder" data-ard-finder>
  <form class="ard-finder-form" data-ard-form>
    <div class="ard-finder-field ard-finder-field-select">
      <label class="ard-finder-label" for="ard-finder-registry">Source</label>
      <select id="ard-finder-registry" class="ard-finder-select" autocomplete="off" data-ard-registry>
        <option value="a2a-curated">A2A Curated Catalog (ard.json — Agent Cards &amp; Coding-Agent Skills)</option>
        <option value="a2a-curated-cards">A2A Curated Catalog — Agent Cards only</option>
        <option value="a2a-curated-skills">A2A Curated Catalog — Coding-Agent Skills (SKILL.md) only</option>
        <option value="ora-a2a">Ora Directory — A2A Agent Cards (first 50)</option>
        <option value="ora-search">Ora Directory — Semantic ARD Search</option>
        <option value="hf-discover">Hugging Face Discover — Semantic ARD Search</option>
      </select>
    </div>
    <div class="ard-finder-field ard-finder-field-query">
      <label class="ard-finder-label" for="ard-finder-query">Filter or query</label>
      <input
        id="ard-finder-query"
        class="ard-finder-input"
        type="search"
        placeholder="e.g. echo, testing, a2a-cli, or a semantic query..."
        data-ard-query
      />
    </div>
    <button class="md-button md-button--primary ard-finder-submit" type="submit">
      Search
    </button>
  </form>

  <div class="ard-finder-presets" role="group" aria-label="Quick searches">
    <button type="button" class="ard-finder-chip" data-ard-preset-registry="a2a-curated-cards" data-ard-preset-query="">
      A2A Curated: Agent Cards
    </button>
    <button type="button" class="ard-finder-chip" data-ard-preset-registry="a2a-curated-skills" data-ard-preset-query="">
      A2A Curated: Coding Skills
    </button>
    <button type="button" class="ard-finder-chip" data-ard-preset-registry="ora-a2a" data-ard-preset-query="">
      Ora: Live A2A Cards
    </button>
    <button type="button" class="ard-finder-chip" data-ard-preset-registry="hf-discover" data-ard-preset-query="a2a">
      HF Discover: a2a
    </button>
  </div>

  <p class="ard-finder-disclosure">
    The A2A Curated Catalog options read this site's static <code>ard.json</code>. Searching Ora Directory or Hugging Face Discover contacts those third-party services (semantic search options send your query text) and displays unvetted live results.
  </p>

  <div class="ard-finder-status">
    <span data-ard-status></span>
    <span class="ard-sr-only" role="status" aria-live="polite" aria-atomic="true" data-ard-live></span>
    <noscript>JavaScript is disabled. Open the ARD JSON manifest linked above or use the CLI commands below.</noscript>
  </div>
  <div class="ard-finder-results" data-ard-results></div>
</div>

### CLI & MCP ARD Registries

Static ARD catalogs can be fetched over HTTP. Live registries expose search APIs, and some also expose MCP endpoints:

| Registry | Maintainer | Endpoint & Catalog |
| :--- | :--- | :--- |
| **A2A Curated Catalog** | `a2aproject` | [`ard.json`](../ard.json) (curated cards + coding skills) · `https://a2a-protocol.org/.well-known/ard.json` (first-party skills) |
| **GitHub Agent Finder** | GitHub / Microsoft | `https://agentfinder.github.com/api/v1/search` · MCP: `https://agentfinder.github.com/api/v1/mcp` · [Catalog](https://github.com/github/agentfinder-catalog) |
| **Cisco AI Catalog (AGNTCY)** | Cisco Outshift | `https://ai-catalog.outshift.io` · [`agntcy/dir`](https://github.com/agntcy/dir) |
| **Desvela ARD Registry** | Desvela | `https://registry.desvela.dev/search` · [Census](https://desvela.ai/census/) |
| **Hugging Face Discover** | Hugging Face | `https://huggingface-hf-discover.hf.space/search` · [`hf-discover`](https://github.com/huggingface/hf-discover) |
| **Ora Directory** | Ora | `https://ora.ai/api/ard/agents` · [ora.directory](https://ora.directory) |

Example CLI queries:

```bash
# A2A First-Party ARD Manifest (official a2aproject coding-agent SKILL.md packages)
curl -sS https://a2a-protocol.org/.well-known/ard.json | jq '.entries[] | {displayName, type, url}'

# GitHub Agent Finder
curl -sS -X POST https://agentfinder.github.com/api/v1/search \
  -H 'content-type: application/json' -d '{"query":{"text":"a2a agent"}}'

# Cisco AI Catalog (AGNTCY) — A2A Agent Cards
curl -sS -G 'https://ai-catalog.outshift.io/v1/agents' --data-urlencode 'filter=type=application/a2a-agent-card+json'

# Desvela ARD Registry
curl -sS -X POST https://registry.desvela.dev/search \
  -H 'content-type: application/json' -d '{"query":{"text":"a2a agent"},"pageSize":5}'

# Hugging Face Discover (or install the hf-discover CLI extension via the repo above)
curl -sS -X POST https://huggingface-hf-discover.hf.space/search \
  -H 'content-type: application/json' -d '{"query":{"text":"a2a"}}'

# Ora Directory — A2A Agent Cards & Semantic Search
curl -sS -G https://ora.ai/api/ard/agents \
  --data-urlencode "filter=type = 'application/a2a-agent-card+json'"
curl -sS -X POST https://ora.ai/api/ard/search \
  -H 'content-type: application/json' -d '{"query":{"text":"a2a"},"pageSize":5}'
```

For additional self-hosted and federated implementations (including SAP Agent Gateway, GoDaddy ANS Finder, and MCP Gateway Registry), see the [ARD Reference Implementations](https://agenticresourcediscovery.org/ref_implementations/).

---

## Curated Public A2A Agents

This is a sample of A2A agents with publicly reachable Agent Cards, alongside major platforms that host private or tenant-scoped A2A endpoints. Inspect any public Agent Card directly with `curl`, [A2A Inspector](https://github.com/a2aproject/a2a-inspector), or [`a2a card get <url>`](https://github.com/a2aproject/a2a-cli).

| Agent / Platform | Category | Discovery | Summary |
| :--- | :--- | :--- | :--- |
| **Agent Runtime in Gemini platform** | Cloud Platform | [Private / Docs](https://docs.cloud.google.com/gemini-enterprise-agent-platform/scale) | Managed Google Cloud runtime, discovery, and orchestration for A2A agents (IAM / OAuth 2.0). |
| **AgentBin Echo Agent** | Developer & Testing | **[Public Agent Card](https://agentbin.greensmoke-1163cb63.eastus.azurecontainerapps.io/echo/.well-known/agent-card.json)** (`v1.0`) | Minimal unauthenticated echo agent for smoke-testing A2A v1.0 clients. |
| **AgentBin Spec Agent** | Developer & Testing | **[Public Agent Card](https://agentbin.greensmoke-1163cb63.eastus.azurecontainerapps.io/spec/.well-known/agent-card.json)** (`v1.0`) | Unauthenticated v1.0 test bed covering 8 skills (streaming, multi-turn, cancel, errors). [Compatibility Dashboard](https://darrelmiller.github.io/agentbin/) |
| **Amazon Bedrock AgentCore** | Cloud Platform | [Private / Docs](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-a2a.html) | Managed AWS runtime and gateway for A2A servers (IAM / OAuth 2.0). |
| **Atlassian Rovo** | Enterprise & SaaS | **[Public Agent Card](https://a2a.atlassian.com/.well-known/agent.json)** (`v0.3`) | Cloud-hosted A2A gateway for Jira and Confluence workflows (OAuth 2.0 PKCE). |
| **Box AI Agents** | Enterprise & SaaS | [Private / Docs](https://developer.box.com/guides/box-ai/ai-agents) | Exposes Box AI agents over A2A for enterprise content workflows (OAuth 2.0 / JWT). |
| **Elastic Agent Builder** | Enterprise & SaaS | [Private / Docs](https://www.elastic.co/docs/explore-analyze/ai-features/agent-builder/a2a-server) | Exposes Elastic Agent Builder agents and Agent Cards (`/api/agent_builder/a2a/{agentId}.json`) over A2A (API key auth). |
| **Gemini Enterprise** | Enterprise & SaaS | [Private / Docs](https://docs.cloud.google.com/gemini/enterprise/docs/register-and-manage-an-a2a-agent) | Google's enterprise AI app and agent hub with native registration and invocation of remote A2A agents (OAuth 2.0 / IAM). |
| **Glean** | Enterprise & SaaS | [Private / Docs](https://docs.glean.com/administration/platform/a2a-server) · [Gemini Guide](https://docs.glean.com/administration/platform/mcp/host-guides/gemini-enterprise-mcp) | Exposes Glean Assistant and custom agents over A2A (`v0.3` / `v1.0`, `/.well-known/agent-card.json`), plus outbound [A2A host](https://docs.glean.com/administration/platform/a2a-host) delegation. |
| **IBM watsonx Orchestrate & Agent Stack** | Cloud Platform | [Private / Docs](https://www.ibm.com/products/watsonx-orchestrate) · [`agentstack`](https://github.com/i-am-bee/agentstack) | Enterprise agent orchestration and open-source BeeAI Agent Stack with A2A support. |
| **Microsoft Foundry & Copilot Studio** | Cloud Platform | [Private / Docs](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent) · [Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-agent-agent-to-agent) | Managed Microsoft agent services supporting inbound and outbound A2A (Entra ID / OAuth 2.0). |
| **MuleSoft A2A Connector** | Enterprise & SaaS | [Private / Docs](https://docs.mulesoft.com/a2a-connector/latest/) | Anypoint connector for publishing and calling A2A agents in enterprise flows. |
| **SAP Agent Gateway & Joule** | Enterprise & SaaS | [Private / Docs](https://architecture.learning.sap.com/docs/ref-arch/c9a3f8) | Production A2A and ARD (`/.well-known/ard.json`) gateway for SAP agents (OAuth 2.0). |
| **ServiceNow AI Agent Fabric** | Enterprise & SaaS | [Private / Docs](https://github.com/ServiceNow/sn-a2a) | Now Assist A2A interoperability with open-source CLI and inspector utilities. |

---

## A2A Clients, Gateways & Bridges

Clients, CLIs, web inspectors, agent meshes, AI gateways, and protocol bridges for discovering, routing, testing, and connecting to A2A agents.

| Client / Tool | Maintainer | Category | Summary |
| :--- | :--- | :--- | :--- |
| **[`a2a-cli`](https://github.com/a2aproject/a2a-cli)** | `a2aproject` | CLI Client | Official Go CLI for fetching Agent Cards (`a2a card get`), sending messages, streaming SSE, and managing tasks. Includes a coding-agent skill. |
| **[`a2a-serve`](https://github.com/a2aproject/a2a-serve)** | `a2aproject` | Coding-Agent & Bot Bridge | Runs ACP coding agents (Claude Code, OpenCode, Copilot CLI, Antigravity CLI) in sandboxes and bridges messengers (Telegram, Discord, email) and webhook-woken personal bots (Dots, Grokbot, Muse) over A2A, Tailscale, Agent Mesh, or SLIM. |
| **[AgentBridge](https://github.com/a2aproject/agentbridge)** | `a2aproject` | Interconnect CLI & Runtime | Rust CLI wrapping terminal coding agents (Claude Code, Copilot, Codex, Cursor Agent, Goose, OpenCode) as DID-signed A2A peers. Includes a coding-agent skill. |
| **[A2A Inspector](https://github.com/a2aproject/a2a-inspector)** | `a2aproject` | Web Validation UI | Official browser debugger for inspecting Agent Cards, validating compliance, and viewing live JSON-RPC and SSE traffic. |
| **[A2A TCK](https://github.com/a2aproject/a2a-tck)** | `a2aproject` | Conformance Client | Official Technology Compatibility Kit for automated protocol compliance testing. |
| **[Agent Mesh](https://github.com/google/agentmesh)** | Google | Agent Mesh & Relay | Private peer-to-peer libp2p mesh for AI agents (`type: a2a`) that rewrites Agent Card URLs across NAT/relays and pairs with `a2a-serve`. [A2A Chat Example](https://github.com/google/agentmesh/tree/main/development/examples/chat-a2a) |
| **[`agentgateway`](https://agentgateway.dev/docs/standalone/latest/documentation/agent/a2a/)** | Linux Foundation | AI & Agent Gateway | Open-source Rust AI data plane with native A2A, MCP, and LLM routing, security policies, and telemetry; pairs with [kagent](https://kagent.dev/) in Kubernetes. [Homepage](https://agentgateway.dev/) |
| **[Agent Router](https://theagentrouter.ai/docs/capabilities/a2a)** | AAIF (Envoy) | AI & Agent Gateway (Preview) | Formerly Envoy AI Gateway (co-created by Tetrate and Bloomberg); preview A2A routing for Agent Cards, JSON-RPC, and SSE via Envoy's `envoy.filters.http.a2a` filter. |
| **[LiteLLM](https://docs.litellm.ai/docs/a2a)** | LiteLLM | AI & Agent Gateway | Unified LLM proxy and A2A Agent Gateway bridging A2A v0.3 and v1.0 clients with cost tracking, iteration budgets, and RBAC across hosted agent backends. |
| **[Gemini CLI](https://github.com/google-gemini/gemini-cli/blob/main/docs/core/remote-agents.md)** | `google-gemini` | Terminal Coding Agent | Open-source terminal agent supporting declarative A2A remote subagents (`kind: remote`, `agent_card_url`) in `.gemini/agents/*.md`. |
| **[Agent Stack (BeeAI) UI](https://github.com/i-am-bee/agentstack)** | Linux Foundation AI & Data | Web UI & Platform | Open-source web client and platform for discovering and running A2A agents with UI extensions. |
| **[`a2abridge`](https://github.com/darrelmiller/a2abridge)** | Community | MCP-to-A2A Bridge | MCP server exposing remote A2A agents as tools for any MCP client. |
| **[`sn-a2a`](https://github.com/ServiceNow/sn-a2a)** | ServiceNow | CLI & Inspector Utilities | Open-source client scripts and inspector utilities for A2A servers and ServiceNow AI Agent Fabric. |

!!! note "Goose (`aaif-goose/goose`)"
    [Goose](https://github.com/aaif-goose/goose) works with A2A networks today through **[AgentBridge](https://github.com/a2aproject/agentbridge)**. Native A2A server and client support inside Goose is tracked in [`aaif-goose/goose#13388`](https://github.com/aaif-goose/goose/issues/13388).

---

## Agent & Coding Frameworks with A2A Support

Agent and application frameworks with verified A2A documentation, official extensions, serving adapters, or maintained samples. Entries are ordered alphabetically.

| Framework | Language(s) | Integration | Summary |
| :--- | :--- | :--- | :--- |
| **[AG2](https://docs.ag2.ai/latest/docs/user-guide/a2a/)** | Python | Native | Multi-agent framework with built-in A2A server and remote agent client. |
| **[Agent Development Kit (ADK)](https://adk.dev/a2a/)** | Python, Go, Java, TypeScript | Native | Code-first agent toolkit with native A2A server publishing (such as Python's `to_a2a()`) and remote A2A agent clients. |
| **[AgentScope](https://doc.agentscope.io/tutorial/task_a2a.html)** | Python | Native | Multi-agent framework with built-in A2A exposure and remote task delegation. |
| **[Agno](https://docs.agno.com/agent-os/interfaces/a2a/introduction)** | Python | Native | AgentOS runtime with a first-class A2A interface for serving and calling remote agents. |
| **[any-agent](https://mozilla-ai.github.io/any-agent/serving/)** | Python | Adapter | Mozilla.ai serving layer exposing Smolagents, OpenAI Agents SDK, LangChain, and CrewAI over A2A. |
| **[BeeAI Framework](https://framework.beeai.dev/integrations/a2a)** | Python, TypeScript | Native | Linux Foundation AI & Data framework with built-in `A2AAgent` client and server adapters. |
| **[CopilotKit](https://docs.copilotkit.ai/a2a)** | TypeScript, Python | Native | Frontend agentic UI framework bridging AG-UI interfaces with backend A2A agents. |
| **[CrewAI](https://docs.crewai.com/en/learn/a2a-agent-delegation)** | Python | Native | Role-based multi-agent framework with native A2A agent delegation. |
| **[CUGA](https://github.com/cuga-project/cuga-agent/tree/main/docs/examples/a2a_two_cuga)** | Python | Native | IBM Research configurable generalist agent with multi-agent A2A collaboration. |
| **[FastA2A](https://github.com/datalayer/fasta2a)** | Python | Native | Lightweight ASGI library (used by Pydantic AI) for serving Python agents over A2A. |
| **[Genkit](https://github.com/a2aproject/a2a-samples/tree/main/samples/js/src/agents/movie-agent)** | TypeScript | Sample | Open-source AI framework demonstrated with an A2A agent in `a2a-samples`. |
| **[Hector](https://github.com/verikod/hector)** | Go | Native | Go multi-agent framework with built-in A2A protocol support. |
| **[Heym](https://heym.run/docs/reference/a2a)** | Multi | Native | Agent runtime with native A2A reference integration. |
| **[kagent](https://kagent.dev/docs/kagent/0.x/concepts/agents/)** | Go, Python (Kubernetes) | Native | Kubernetes-native agentic framework that discovers and invokes cluster agents over A2A (pairs with [`agentgateway`](https://agentgateway.dev/)). |
| **[Koog](https://docs.koog.ai/a2a-protocol-overview/)** | Kotlin (JVM / Multiplatform) | Native | JetBrains' Kotlin agent framework with native A2A client and server modules. |
| **[LangChain4j](https://docs.langchain4j.dev/tutorials/agents/#a2a-integration)** | Java | Native | Java agent framework with A2A integration in its `langchain4j-agentic-a2a` module (alongside `langchain4j-agentic`). |
| **[LangGraph](https://docs.langchain.com/langsmith/server-a2a)** | Python, TypeScript | Platform | LangGraph agents deployed on LangSmith Agent Server expose an A2A server endpoint. |
| **[LiteLLM](https://docs.litellm.ai/docs/a2a)** | Python | Native | Unified LLM proxy and gateway with native A2A agent routing and authentication. |
| **[LlamaIndex](https://github.com/a2aproject/a2a-samples/tree/main/samples/python/agents/llama_index_file_chat)** | Python | Sample | Data-centric agent framework demonstrated with an A2A server in `a2a-samples`. |
| **[Locus](https://locusagents.ai/concepts/multi-agent/a2a/)** | Python | Native | Oracle Generative AI multi-agent SDK with built-in A2A server hosting, client delegation, and card generation. |
| **[Mastra](https://mastra.ai/docs/connections/a2a)** | TypeScript | Native | Agent framework with native A2A v0.3.0 server publishing (`/.well-known/{agent}/agent-card.json`) and remote `A2AAgent` delegation. |
| **[Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)** | .NET, Python | Native | Unified Microsoft agent SDK with native `A2AAgent` and `A2ACardResolver`. |
| **[Noorle](https://noorle.com/docs/reference/a2a/overview)** | Multi | Native | Agent platform with built-in A2A endpoint integration. |
| **[Pydantic AI](https://ai.pydantic.dev/a2a/)** | Python | Native | Type-safe Python agent framework with built-in A2A server support via FastA2A. |
| **[Quilzo](https://quilzo.github.io/a2a/)** | Multi | Native | Agent framework with native A2A protocol support. |
| **[Semantic Kernel](https://devblogs.microsoft.com/agent-framework/guest-blog-building-multi-agent-solutions-with-semantic-kernel-and-a2a-protocol/)** | .NET, Python | Adapter / Samples | Enterprise AI orchestration SDK with A2A multi-agent integration guides. |
| **[Slide (Tyler)](https://slide.mintlify.app/guides/a2a-integration)** | Python | Native | Agent framework with built-in A2A integration. |
| **[Spring AI A2A](https://github.com/spring-ai-community/spring-ai-a2a)** | Java | Extension | Spring AI Community module for exposing and invoking Spring AI agents over A2A. |
| **[Strands Agents](https://strandsagents.com/latest/documentation/docs/user-guide/concepts/multi-agent/agent-to-agent/)** | Python, TypeScript | Native | AWS model-driven agent SDK with built-in A2A multi-agent delegation. |

For official language SDKs (Python, Go, Java, JavaScript/TypeScript, C#/.NET, and Rust), see the [A2A SDK Overview](../sdk/index.md). For community-maintained SDKs, see [Community SDKs](../community.md#community-sdks).

---

## Suggesting an Entry

This directory is curated to highlight representative, working A2A implementations rather than serve as an open submission list.

- **Nominate an agent, client, or framework:** Start a thread in [A2A GitHub Discussions](https://github.com/a2aproject/A2A/discussions) with your public Agent Card URL (validated with [A2A Inspector](https://github.com/a2aproject/a2a-inspector) or `a2a card get`) or official A2A integration documentation. Maintainers review nominations periodically for inclusion in this page and [`ard.json`](../ard.json).
- **Add a company to the Partners list:** Commercial offerings seeking a listing on [A2A Partners](../partners.md) should follow the [Partner PR Guide](https://github.com/a2aproject/A2A/blob/main/PARTNER_GUIDE.md).
- **Publish for open discovery:** Any service can make its agent eligible for discovery by ARD registries and crawlers without waiting for manual curation by hosting `/.well-known/agent-card.json` and an [ARD manifest](https://agenticresourcediscovery.org/) (`/.well-known/ard.json`) on its own domain.
- **Maintenance:** Entries with unreachable Agent Cards, broken documentation links, or archived repositories may be removed during periodic reviews.
