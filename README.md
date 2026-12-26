# TokenStack FDE course: hands-on labs

21 labs that go with the **Forward Deployed Engineer** course on the [TokenStack](https://www.youtube.com/channel/UCt1r9s6fNyGLWK8AUiVbFoQ) YouTube channel. Each video has a "Your hands-on session" chapter that uses the matching folder here.

Everything runs on your own laptop with a free local model. You don't need an API key.

Looking for the **AI engineering** course? Its one-page PDF summaries are in [ai-engineering-notes](ai-engineering-notes).

## Read this first: what was tested

- **The labs were run only against a stand-in for the AI model, not a real one.** The stand-in (`tests/mock_llm_server.py`) answers by simple rules. It proves that the code runs. It says nothing about how well a real model answers.
- With a real model, the wording, timings and scores you see will differ from the ones in the videos.
- Tests ran on Linux with Python 3.13 in December 2026. macOS, Windows, Docker builds and cloud services were not tested.
- All companies, people, orders and numbers in the data files are made up.

Found something that doesn't work with your model? Please open an issue and say which model you used.

## Start here

You need Python 3.10 or newer and [Ollama](https://ollama.com).

```bash
git clone https://github.com/varunrk2019/tokenstack-fde-labs.git
cd tokenstack-fde-labs
ollama pull qwen2.5:3b          # chat model, about 1.9 GB
ollama pull nomic-embed-text    # embedding model, about 270 MB
cd m01-agent-foundations        # then follow the README in that folder
```

Some videos say "unzip the lab". When you clone this repository, the folders are already unzipped, so go straight to `cd`.

The setup commands in each lab are for a Mac. On Linux, install Ollama and [uv](https://docs.astral.sh/uv/) from their own sites instead of with `brew`; the rest is the same. On Windows, use WSL.

**Want to use another model?** Labs that call a model read two settings, `LLM_BASE_URL` and `LLM_MODEL`, and work with any OpenAI-compatible service. A paid service will charge you.

**No model at all?** You can still run most labs against the stand-in:

```bash
bash tests/run_all_with_mock.sh     # inside a lab folder that has this file
```

## The labs

| # | Folder | What you practise | Goes with the video |
|---|---|---|---|
| 1 | [m01-agent-foundations](m01-agent-foundations/) | Agent foundations (ReAct from scratch, 4 patterns, memory, CRM lead qualifier) | AI Agents Explained: What a Forward Deployed Engineer Does, ReAct, Tool Calling, Memory |
| 2 | [m02-llm-internals](m02-llm-internals/) | How LLMs work, and context engineering | How LLMs Really Work: Tokens, Attention, KV Cache, GPU Memory and Context Windows |
| 3 | [m03-rag](m03-rag/) | RAG agents, from scratch and with LangChain (SupportDesk-RAG) | RAG Tutorial: Chunking, Embeddings, Reranking, Citations and Retrieval Metrics |
| 4 | [m04-hybrid-search](m04-hybrid-search/) | Hybrid search (keyword + meaning), with Qdrant | Hybrid Search for RAG: BM25, Vector Search, HNSW and Reciprocal Rank Fusion |
| 5 | [m05-langgraph](m05-langgraph/) | LangGraph, multi-agent systems and human approval | LangGraph Multi-Agent Systems: State, Handoffs, Human Approval and Checkpoints |
| 6 | [m06-voice](m06-voice/) | Voice agents (speech to text, model, text to speech) | Build a Voice AI Agent: Speech to Text, Latency Budget, Turn-Taking and Barge-In |
| 7 | [m07-tools-mcp](m07-tools-mcp/) | Tools and protocols: function calling, MCP, A2A and skills | MCP and A2A Explained: Tool Calling, MCP Servers and Tool Security for AI Agents |
| 8 | [m08-evals](m08-evals/) | Evals, observability and LLMOps | LLM Evals and Observability: Golden Sets, LLM Judges, Tracing and CI Gates |
| 9 | [m09-security](m09-security/) | AI security and guardrails | AI Agent Security: Prompt Injection, Guardrails, PII Masking and Red Teaming |
| 10 | [m10-model-choice](m10-model-choice/) | Choosing models, sizing them, and fine-tuning | How to Choose an LLM: GPU Memory Math, Quantization, LoRA and Fine-Tuning |
| 11 | [m11-serving](m11-serving/) | Private model serving, capacity and reliability | Serving LLMs in Production: Load Testing, GPU Sizing, Batching and SLOs |
| 12 | [m12-agent-sdks](m12-agent-sdks/) | Agent frameworks and cloud platforms | AI Agent Frameworks Compared: OpenAI Agents SDK, LangGraph and Cloud Platforms |
| 13 | [m13-ship](m13-ship/) | Ship and run it | Deploy an AI Agent to Production: FastAPI, CI Eval Gates and Canary Rollouts |
| 14 | [m14-enterprise-data](m14-enterprise-data/) | Enterprise data and integration | Enterprise Data for AI: Text-to-SQL, Change Data Capture and Permissions |
| 15 | [m15-identity-compliance](m15-identity-compliance/) | Identity and compliance | Can Your AI Agent Pass a Bank's Security Review? SSO, RBAC and Audit Logs |
| 16 | [m16-engagement-1](m16-engagement-1/) | Running an engagement, part 1 | Why AI Pilots Fail: Discovery, Success Metrics, Estimates, Pricing and the SOW |
| 17 | [m17-engagement-2](m17-engagement-2/) | Running an engagement, part 2 | Delivering an AI Project: Status Reports, Drift, Incidents, Cost and Handover |
| 18 | [m18-priorauth](m18-priorauth/) | Capstone, a prior authorisation assistant end to end | Build an AI Prior Authorization Assistant for Healthcare: End-to-End Project |
| 19 | [m19-agent-patterns](m19-agent-patterns/) | Interview-pattern agents | AI Agent Interview Questions: Research Agent, Text-to-SQL and Self-Improving Agents |
| 20 | [m20-coding-rounds](m20-coding-rounds/) | FDE coding rounds | FDE Coding Interview: Rate Limiter, Idempotent API, SQL Windows, Debugging, AI Code Review |
| 21 | [m21-case-behavioural-security](m21-case-behavioural-security/) | Case, customer, behavioural and security rounds | FDE Interview Prep: Case Round, Customer Pushback, Behavioural and Security Rounds |

## How each folder is laid out

- `README.md`: setup, the steps in order, and what you should see.
- `step1_...`, `step2_...`: run these in order.
- `bugs/`: small programs with planted mistakes for you to find.
- `solutions/`: worked answers. Try first, then look.
- `tests/`: checks that the code runs.

Labs 10, 15, 16, 17, 20 and 21 need no AI model for their main steps.

## Safety

Lab 9 contains prompt injection examples. They are there to test your own agent. Don't use them on systems you don't own.

## Licence

MIT. See [LICENSE](LICENSE).
