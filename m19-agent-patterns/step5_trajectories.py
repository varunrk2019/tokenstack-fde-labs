"""Step 5. Evaluate the path, not just the answer: steps taken, tool errors, repeated calls, citations, and cost, for the
agents from steps 1 and 3."""
import json, re
import agent, tools, sql_tools
from common.llm import USAGE
sql_tools.build()
runs = [("research", agent.run("Research with citations.", "What do Vendor A and Vendor B charge for vector storage, and which offers an India region?",
                               tools.SCHEMAS, {"search_docs": tools.search_docs, "read_doc": tools.read_doc})),
        ("sql", agent.run("Answer with run_sql.", "What's the total order amount for customers in Bangalore?", sql_tools.SCHEMA, {"run_sql": sql_tools.run_sql}))]
print(f"{'agent':10} {'steps':>5} {'tool errors':>11} {'empty results':>13} {'cites':>6} {'stopped':>8}")
for name, (ans, trace, why) in runs:
    calls = [t for t in trace if len(t) > 2]
    errs = sum(t[2].startswith(("ERROR", "BLOCKED")) for t in calls)
    empty = sum(t[2].startswith("0 rows") for t in calls)
    cites = len(set(re.findall(r"\[(D\d+)\]", ans or "")))
    print(f"{name:10} {len(calls):5} {errs:11} {empty:13} {cites:6} {why:>8}")
print(f"\ntotal model calls {USAGE['calls']}, tokens {USAGE['prompt_tokens'] + USAGE['completion_tokens']}")
print("Track these per release: a jump in steps or empty results often shows a regression before answer quality does.")
