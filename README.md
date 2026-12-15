# Agent2Agent (A2A) Protocol

Part of the <a href="https://aaif.io/"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/aaif/AAIF_Primary_Logo_White.svg"><img src="docs/assets/aaif/AAIF_Primary_Logo_Black.svg" alt="Agentic AI Foundation" height="40" style="vertical-align: middle;"></picture></a>

[![PyPI - Version](https://img.shields.io/pypi/v/a2a-sdk)](https://pypi.org/project/a2a-sdk)
[![Apache License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
<a href="https://codewiki.google/github.com/a2aproject/a2a">
  <img src="https://www.gstatic.com/_/boq-sdlc-agents-ui/_/r/Mvosg4klCA4.svg" alt="Ask Code Wiki" height="20">
</a>

<details>
  <summary>🌐 Language</summary>
  <p><a href="README.md" lang="en">English</a> (original)</p>
  <p>These links open machine translations of the README on <code>main</code> in Google Translate.</p>
  <p>
    <a href="https://translate.google.com/translate?sl=en&amp;tl=zh-CN&amp;u=https%3A%2F%2Fgithub.com%2Fa2aproject%2FA2A%2Fblob%2Fmain%2FREADME.md" lang="zh-CN">简体中文</a>
    | <a href="https://translate.google.com/translate?sl=en&amp;tl=zh-TW&amp;u=https%3A%2F%2Fgithub.com%2Fa2aproject%2FA2A%2Fblob%2Fmain%2FREADME.md" lang="zh-TW">繁體中文</a>
    | <a href="https://translate.google.com/translate?sl=en&amp;tl=ja&amp;u=https%3A%2F%2Fgithub.com%2Fa2aproject%2FA2A%2Fblob%2Fmain%2FREADME.md" lang="ja">日本語</a>
    | <a href="https://translate.google.com/translate?sl=en&amp;tl=ko&amp;u=https%3A%2F%2Fgithub.com%2Fa2aproject%2FA2A%2Fblob%2Fmain%2FREADME.md" lang="ko">한국어</a>
    | <a href="https://translate.google.com/translate?sl=en&amp;tl=hi&amp;u=https%3A%2F%2Fgithub.com%2Fa2aproject%2FA2A%2Fblob%2Fmain%2FREADME.md" lang="hi">हिन्दी</a>
    | <a href="https://translate.google.com/translate?sl=en&amp;tl=th&amp;u=https%3A%2F%2Fgithub.com%2Fa2aproject%2FA2A%2Fblob%2Fmain%2FREADME.md" lang="th">ไทย</a>
    | <a href="https://translate.google.com/translate?sl=en&amp;tl=fr&amp;u=https%3A%2F%2Fgithub.com%2Fa2aproject%2FA2A%2Fblob%2Fmain%2FREADME.md" lang="fr">Français</a>
    | <a href="https://translate.google.com/translate?sl=en&amp;tl=de&amp;u=https%3A%2F%2Fgithub.com%2Fa2aproject%2FA2A%2Fblob%2Fmain%2FREADME.md" lang="de">Deutsch</a>
    | <a href="https://translate.google.com/translate?sl=en&amp;tl=es&amp;u=https%3A%2F%2Fgithub.com%2Fa2aproject%2FA2A%2Fblob%2Fmain%2FREADME.md" lang="es">Español</a>
    | <a href="https://translate.google.com/translate?sl=en&amp;tl=it&amp;u=https%3A%2F%2Fgithub.com%2Fa2aproject%2FA2A%2Fblob%2Fmain%2FREADME.md" lang="it">Italiano</a>
    | <a href="https://translate.google.com/translate?sl=en&amp;tl=ru&amp;u=https%3A%2F%2Fgithub.com%2Fa2aproject%2FA2A%2Fblob%2Fmain%2FREADME.md" lang="ru">Русский</a>
    | <a href="https://translate.google.com/translate?sl=en&amp;tl=pt&amp;u=https%3A%2F%2Fgithub.com%2Fa2aproject%2FA2A%2Fblob%2Fmain%2FREADME.md" lang="pt">Português</a>
    | <a href="https://translate.google.com/translate?sl=en&amp;tl=nl&amp;u=https%3A%2F%2Fgithub.com%2Fa2aproject%2FA2A%2Fblob%2Fmain%2FREADME.md" lang="nl">Nederlands</a>
    | <a href="https://translate.google.com/translate?sl=en&amp;tl=pl&amp;u=https%3A%2F%2Fgithub.com%2Fa2aproject%2FA2A%2Fblob%2Fmain%2FREADME.md" lang="pl">Polski</a>
    | <a href="https://translate.google.com/translate?sl=en&amp;tl=ar&amp;u=https%3A%2F%2Fgithub.com%2Fa2aproject%2FA2A%2Fblob%2Fmain%2FREADME.md" lang="ar">العربية</a>
    | <a href="https://translate.google.com/translate?sl=en&amp;tl=fa&amp;u=https%3A%2F%2Fgithub.com%2Fa2aproject%2FA2A%2Fblob%2Fmain%2FREADME.md" lang="fa">فارسی</a>
    | <a href="https://translate.google.com/translate?sl=en&amp;tl=tr&amp;u=https%3A%2F%2Fgithub.com%2Fa2aproject%2FA2A%2Fblob%2Fmain%2FREADME.md" lang="tr">Türkçe</a>
    | <a href="https://translate.google.com/translate?sl=en&amp;tl=vi&amp;u=https%3A%2F%2Fgithub.com%2Fa2aproject%2FA2A%2Fblob%2Fmain%2FREADME.md" lang="vi">Tiếng Việt</a>
    | <a href="https://translate.google.com/translate?sl=en&amp;tl=id&amp;u=https%3A%2F%2Fgithub.com%2Fa2aproject%2FA2A%2Fblob%2Fmain%2FREADME.md" lang="id">Bahasa Indonesia</a>
    | <a href="https://translate.google.com/translate?sl=en&amp;tl=as&amp;u=https%3A%2F%2Fgithub.com%2Fa2aproject%2FA2A%2Fblob%2Fmain%2FREADME.md" lang="as">অসমীয়া</a>
  </p>
</details>

<!-- markdownlint-disable MD041 -->
<div style="text-align: center;">
  <div class="centered-logo-text-group">
    <img src="docs/assets/a2a_logo/color/SVG/a2a_color.svg" alt="Agent2Agent Protocol Logo" width="100">
    <h1>Agent2Agent (A2A) Protocol</h1>
  </div>
</div>

**An open protocol enabling communication and interoperability between opaque agentic applications.**

The Agent2Agent (A2A) protocol addresses a critical challenge in the AI landscape: enabling gen AI agents, built on diverse frameworks by different companies running on separate servers, to communicate and collaborate effectively - as agents, not just as tools. A2A aims to provide a common language for agents, fostering a more interconnected, powerful, and innovative AI ecosystem.

With A2A, agents can:

- Discover each other's capabilities.
- Negotiate interaction modalities (text, forms, media).
- Securely collaborate on long-running tasks.
- Operate without exposing their internal state, memory, or tools.

## DeepLearning.AI Course

[![A2A DeepLearning.AI](https://img.youtube.com/vi/4gYm0Rp7VHc/maxresdefault.jpg)](https://goo.gle/dlai-a2a)

Join this short course on [A2A: The Agent2Agent Protocol](https://goo.gle/dlai-a2a), built in partnership with Google Cloud and IBM Research, and taught by [Holt Skinner](https://github.com/holtskinner), [Ivan Nardini](https://github.com/inardini), and [Sandi Besen](https://github.com/sandijean90).

**What you'll learn:**

- **Make agents A2A-compliant:** Expose agents built with frameworks like Google ADK, LangGraph, or BeeAI as A2A servers.
- **Connect agents:** Create A2A clients from scratch or using integrations to connect to A2A-compliant agents.
- **Orchestrate workflows:** Build sequential and hierarchical workflows of A2A-compliant agents.
- **Multi-agent systems:** Build a healthcare multi-agent system using different frameworks and see how A2A enables collaboration.
- **A2A and MCP:** Learn how A2A complements MCP by enabling agents to collaborate with each other.

## Why A2A?

As AI agents become more prevalent, their ability to interoperate is crucial for building complex, multi-functional applications. A2A aims to:

- **Break Down Silos:** Connect agents across different ecosystems.
- **Enable Complex Collaboration:** Allow specialized agents to work together on tasks that a single agent cannot handle alone.
- **Promote Open Standards:** Foster a community-driven approach to agent communication, encouraging innovation and broad adoption.
- **Preserve Opacity:** Allow agents to collaborate without needing to share internal memory, proprietary logic, or specific tool implementations, enhancing security and protecting intellectual property.

### Key Features

- **Standardized Communication:** JSON-RPC 2.0 over HTTP(S).
- **Agent Discovery:** Via "Agent Cards" detailing capabilities and connection info.
- **Flexible Interaction:** Supports synchronous request/response, streaming (SSE), and asynchronous push notifications.
- **Rich Data Exchange:** Handles text, files, and structured JSON data.
- **Enterprise-Ready:** Designed with security, authentication, and observability in mind.

## Getting Started

- 📚 **Explore the Documentation:** Visit the [Agent2Agent Protocol Documentation Site](https://a2a-protocol.org) for a complete overview, the full protocol specification, tutorials, and guides.
- 📝 **View the Specification:** [A2A Protocol Specification](https://a2a-protocol.org/latest/specification/)
- Use the SDKs:
    - [🐍 A2A Python SDK](https://github.com/a2aproject/a2a-python) `pip install a2a-sdk`
    - [🐿️ A2A Go SDK](https://github.com/a2aproject/a2a-go) `go get github.com/a2aproject/a2a-go`
    - [🧑‍💻 A2A JS SDK](https://github.com/a2aproject/a2a-js) `npm install @a2a-js/sdk`
    - [☕️ A2A Java SDK](https://github.com/a2aproject/a2a-java) using maven
    - [🔷 A2A .NET SDK](https://github.com/a2aproject/a2a-dotnet) using [NuGet](https://www.nuget.org/packages/A2A) `dotnet add package A2A`
    - [🦀 A2A Rust SDK](https://github.com/a2aproject/a2a-rs) `cargo add a2a-lf`
- 🎬 Use our [samples](https://github.com/a2aproject/a2a-samples) to see A2A in action

## Contributing

We welcome community contributions to enhance and evolve the A2A protocol!

- **Questions & Discussions:** Join our [GitHub Discussions](https://github.com/a2aproject/A2A/discussions) or the [A2A Discord server](https://discord.gg/a2aprotocol).
- **Issues & Feedback:** Report issues or suggest improvements via [GitHub Issues](https://github.com/a2aproject/A2A/issues).
- **Contribution Guide:** See our [CONTRIBUTING.md](CONTRIBUTING.md) for details on how to contribute.
- **Private Feedback:** Use this [Google Form](https://goo.gle/a2a-feedback).
- **Partner Program:** Google Cloud customers can join our partner program via this [form](https://goo.gle/a2a-partner).

## What's next

### Protocol Enhancements

- **Agent Discovery:**
    - Formalize inclusion of authorization schemes and optional credentials directly within the `AgentCard`.
- **Agent Collaboration:**
    - Investigate a `QuerySkill()` method for dynamically checking unsupported or unanticipated skills.
- **Task Lifecycle & UX:**
    - Support for dynamic UX negotiation _within_ a task (e.g., agent adding audio/video mid-conversation).
- **Client Methods & Transport:**
    - Explore extending support to client-initiated methods (beyond task management).
    - Improvements to streaming reliability and push notification mechanisms.

## About

The A2A Protocol is an open source project under the Linux Foundation, contributed by Google. It is licensed under the [Apache License 2.0](LICENSE) and is open to contributions from the community.
