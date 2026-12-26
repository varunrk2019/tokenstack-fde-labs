"""Step 3. A text-to-SQL agent that checks its own results: when a query returns nothing, it looks at the real values
and tries again, instead of answering 'zero'."""
import json
import agent, sql_tools
sql_tools.build()
SYSTEM = "Answer questions about the shop database with run_sql. If a query returns 0 rows, inspect the actual values before answering."
ans, trace, why = agent.run(SYSTEM, "What's the total order amount for customers in Bangalore?", sql_tools.SCHEMA, {"run_sql": sql_tools.run_sql})
for t in trace:
    if t[0] == "run_sql": print(f"   SQL {json.loads(t[1])['sql'][:100]}\n      -> {t[2]}")
print(f"\n{ans}  (stopped: {why})")
print(f"\nguard check: {sql_tools.run_sql('SELECT 1; DROP TABLE orders')}")
print("The first query was valid and returned nothing: the database says Bengaluru. Empty results are a signal, not an answer.")
