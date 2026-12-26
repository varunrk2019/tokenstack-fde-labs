# The same building blocks on each platform (as of late 2026; check current docs before you quote these)

| Building block | AWS | Google Cloud | Microsoft Azure | Do it yourself |
|---|---|---|---|---|
| Framework | Strands Agents, or any (LangGraph etc.) | Agent Development Kit (ADK) | Microsoft Agent Framework (Semantic Kernel + AutoGen) | LangGraph, OpenAI Agents SDK, plain Python |
| Managed runtime | Bedrock AgentCore Runtime | Agent Runtime on Google's Agent Platform (was Vertex AI Agent Engine) | Microsoft Foundry Agent Service (formerly Azure AI Foundry) | containers on Kubernetes or a VM |
| Models | Bedrock model catalogue | Model Garden | Foundry models | vLLM, Ollama, any API |
| Memory and sessions | AgentCore Memory | Sessions, Memory Bank | Foundry conversations and memory | Postgres, Redis, a checkpointer (lab 5) |
| Tools and identity | AgentCore Gateway, Identity | ADK tools, Google identity | Foundry tools, Entra ID | MCP servers (lab 7), OAuth |
| Observability | AgentCore Observability, CloudWatch | Cloud Trace, Cloud Logging | Azure Monitor, Application Insights | OpenTelemetry, Langfuse (lab 8) |

How to choose: start from where the customer's data and identity already live. A bank on Azure with Entra ID
will want Microsoft Foundry; a Google Workspace shop will look at Google's Agent Platform first. Keep tools as MCP and logic in your own code,
so the managed runtime is a deployment choice, not a rewrite.
