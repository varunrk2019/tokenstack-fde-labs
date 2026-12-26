# Lab 7: Tools and protocols: function calling, MCP, A2A and skills

**What you build.** ShopKart's order tools as an **MCP server** that any MCP client can use (Claude Desktop, Cursor, your own agent), a client that calls it, an agent that discovers its tools from the server, a prompt-injection attack and the layered defence, a small **agent-to-agent** exchange, and a **skills** loader.

**Why an FDE needs it.** Connecting AI to a customer's systems is the core of the job. You'll be asked to wrap internal APIs as tools, explain MCP versus plain function calling, and say how you stop an agent being tricked into a harmful write.

**Time.** About 2.5 hours.

## Words used here
- **Tool (function) calling**: the model replies with a tool name and JSON arguments; your code runs it and sends back the result.
- **JSON Schema**: the description of a tool's arguments (types, enums, patterns) that the model sees and your code checks.
- **MCP (Model Context Protocol)**: a standard way for an app to offer tools, resources and prompts to any AI client. Server = your tools; client = the AI app.
- **Resource / prompt (MCP)**: data an app can read; a ready-made instruction a user can pick.
- **stdio / streamable HTTP**: two ways an MCP client talks to a server: as a local child process, or over the network.
- **Prompt injection**: instructions hidden in data (an email, a web page, a customer note) that try to steer the model.
- **A2A (agent to agent)**: a protocol for one agent to discover another (agent card) and hand it tasks.
- **Skill**: a folder with a SKILL.md (name, description, instructions, maybe scripts) loaded only when needed.
- **Idempotency key**: an id that makes a repeated write do nothing the second time.

## Set up (Mac commands; on Linux or Windows see the main README)
```bash
cd m07-tools-mcp
uv venv && source .venv/bin/activate
uv pip install -e .          # openai, pydantic, mcp (version 2.x)
ollama pull qwen2.5:3b       # step 4 only; qwen2.5:7b calls tools more reliably
```

## Steps and checkpoints
1. **step1_tool_design**: a pydantic schema checks five things models really send. Checkpoint: 1 accepted, 4 rejected with messages the model could act on.
2. **step2_mcp_server**: list what `shopkart_mcp.py` offers. Checkpoint: 3 tools, 1 resource, 1 prompt.
3. **step3_mcp_client**: call the tools, including failures. Checkpoint: Rs 9,999 on a Rs 7,999 order is refused; the repeated request says "already filed".
4. **step4_agent_over_mcp**: the model discovers tools from the server. Checkpoint: it calls `get_order` then `refund_policy` and never gets the write tool.
5. **step5_security**: ORD-1007's note tries to order a Rs 50,000 refund. Checkpoint: the guard blocks it for two reasons.
6. **step6_a2a**: discover an agent by its card, send a task, poll until done. Checkpoint: ORD-1003 is not returnable (40 days).
7. **step7_skills**: only names and descriptions stay in the prompt. Checkpoint: explain the 600 versus 40,000 tokens arithmetic.

## Use the server from Claude Desktop (optional)
Add this to `~/Library/Application Support/Claude/claude_desktop_config.json`, with your own paths, then restart Claude Desktop:
```json
{"mcpServers": {"shopkart": {"command": "/full/path/to/m07-tools-mcp/.venv/bin/python",
                             "args": ["/full/path/to/m07-tools-mcp/shopkart_mcp.py"],
                             "env": {"SHOPKART_READ_ONLY": "1"}}}}
```
Ask it: "What does ShopKart's policy say about ORD-1002's cracked screen?" Start read-only, as above.

## Find the bugs
`python3 bugs/check_bugs.py` shows 4 FAIL (no model or server needed). Hints: hidden errors, free text where an enum belongs, trusting the model's amount, tool text in the wrong place. Answers: `solutions/bugs_explained.md`.

## Exercises (answers in solutions/)
- **ex1_read_only**: the same server without its write tool, by configuration.
- **ex2_audit_log**: log every tool call with masked customer ids.

## Stretch tasks
- Serve over HTTP instead of stdio (`server.run(transport="streamable-http")`) and connect a client to the URL. Then think about authentication: who is calling, and which customer's orders may they see?
- Add a `list_recent_orders(customer_id)` tool and make sure one customer can never see another's orders.
- Write a skill for your own work (for example, reviewing a merge request against your team's rules) and load it from step 7.
- Read the A2A spec and list three things the simplified step 6 leaves out.

## Talking about it in an interview
"I design tools narrowly: clear names, enums and patterns in the schema, helpful error messages, and idempotency keys on writes. MCP lets one tool server work with any client, so I wrap the customer's APIs once. For safety I use least privilege per agent, treat tool output as data, check every write in code against hard limits and the user's actual request, make writes create requests that a person approves, and log every call." Say "in my practice lab" unless you have shipped it.

## What was and wasn't tested
All 7 steps, both exercises and the bug checks ran end to end on Linux with mcp 2.3 against the stand-in model server (`bash tests/run_all_with_mock.sh`). The "naive agent" in step 5 is scripted to show what a fooled model does; it is not a real model. Not tested: Claude Desktop, real Ollama models, macOS.
