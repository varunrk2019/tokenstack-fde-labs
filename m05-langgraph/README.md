# Lab 5: LangGraph, multi-agent systems and human approval

**What you build.** A refund agent for an example online shop, ShopKart. It reads a ticket, looks up the order, applies the refund policy in code, **pauses for a support lead's approval above Rs 5,000**, pays once, and writes the reply. Then: the same loop as a ReAct graph with tools, a supervisor with three workers, checkpoints on disk, time travel, parallel triage, and an evaluation of the path the agent took.

**Why an FDE needs it.** Customers trust agents with money and records only when a person can approve risky steps, the run survives a restart, and you can show exactly what happened. LangGraph gives you those three things. Interviewers ask "how do you put a human in the loop?" and "how do you stop an agent looping?".

**Time.** About 3 hours, plus stretch tasks.

## Words used here
- **State**: one dictionary that flows through the graph. Each node returns the part it changed.
- **Node / edge / conditional edge**: a function; "run this next"; "pick what runs next from the state".
- **Reducer**: how a node's output is merged into the state. `operator.add` appends lists; without it a list is replaced.
- **Checkpointer**: saves the state after every node (`MemorySaver` in memory, `SqliteSaver` on disk). Needed for pausing and resuming.
- **Thread**: one saved conversation, named by `thread_id`.
- **interrupt / Command(resume=...)**: pause inside a node and wait; continue with the human's answer.
- **Supervisor**: a model that picks which worker runs next.
- **Send**: start the same node many times in parallel with different inputs.
- **Idempotency key**: an id that makes a repeated payment call do nothing the second time.

## Set up (Mac commands; on Linux or Windows see the main README)
```bash
cd m05-langgraph
uv venv && source .venv/bin/activate
uv pip install -e .        # langgraph, sqlite checkpointer, langchain-openai
ollama pull qwen2.5:3b     # if not already there; qwen2.5:7b follows tool calls more reliably
```

## Steps and checkpoints
1. **step1_graph_basics**: three teams, a keyword router, no model.
   Checkpoint: paste the Mermaid text into mermaid.live. Remove `Annotated[..., operator.add]` from `steps` and see what breaks.
2. **step2_tool_agent**: model node and tool node in a loop (`tools_condition`).
   Checkpoint: the model calls `get_order` then `refund_policy`. With the 3B model it may pick the wrong policy section; note it, try `LLM_MODEL=qwen2.5:7b`.
3. **step3_supervisor**: supervisor picks orders, policy, writer, then FINISH; code checks every choice and stops at 6 turns.
   Checkpoint: count the model calls. Explain when a supervisor is worth that cost.
4. **step4_hitl**: T2 (Rs 7,999) pauses; the lead approves; T6 (Rs 11,999) is refused.
   `approvals.py` decides who may answer: a customer, a clerk without the role, and a lead asking for their own refund are all refused.
   Checkpoint: "refunds issued so far: []" at the pause and after the three refusals, one refund after approval, none for T6.
5. **step5_persistence**: pause, "restart", resume from SQLite; then fork from the checkpoint before `decide`.
   Checkpoint: the fork prints "duplicate ignored". Explain why that is good news.
6. **step6_parallel**: 8 tickets triaged in parallel with `Send`, results streamed.
   Checkpoint: Rs 21,446 to pay out (1,299 + 7,999 + 149 + 11,999), T2 and T6 waiting.
7. **step7_eval**: every ticket checked on action, amount, approval, and the path.
   Checkpoint: 8/8 with the stand-in. With a real model, failures usually come from `extract`; read its log line.

## Find the bugs
`python3 bugs/check_bugs.py` shows 4 FAIL (no model needed). Hints: a missing reducer, trusting the model's routing, a payment before a pause, one shared thread. Answers: `solutions/bugs_explained.md`.

## Exercises (answers in solutions/)
- **ex1_escalation**: send legal or angry tickets straight to a human before any decision.
- **ex2_approval_timeout**: find approvals waiting more than 4 hours.

## Stretch tasks
- Let the lead change the amount when approving (`{"approved": true, "amount": 5000}`) and make `refund` pay the approved amount. Add a check that it can only go down.
- Add `interrupt_before=["refund"]` at compile time instead of calling `interrupt()` in a node, and compare.
- Replace the stand-in payment with a small FastAPI service and make the idempotency key survive a restart.
- Add a second tenant (another shop) with a different approval limit, read from config by thread.
- Turn step 7 into a pytest file and run it in CI (module 13).

## Talking about it in an interview
"Risky actions go behind an interrupt: the graph checkpoints, pauses, and resumes with the approver's answer. Side effects come after the approval and carry an idempotency key, because a resumed node re-runs. The model reads and writes text; code decides money and routing, with a turn limit and a fallback for unknown choices. I evaluate the path, not only the final answer." Say "in my practice lab" unless you have shipped it.

## What was and wasn't tested
All 7 steps, both exercises and the bug checks ran end to end on Linux against the stand-in server (`bash tests/run_all_with_mock.sh`), with LangGraph 1.3 and the SQLite checkpointer. Not tested: real Ollama models (tool-calling quality varies by model), macOS.
