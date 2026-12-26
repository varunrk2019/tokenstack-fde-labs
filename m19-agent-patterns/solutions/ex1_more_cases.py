"""Exercise 1 solution: five test questions per agent, with the expected facts, run before claiming it works."""
import _path  # noqa: F401
import json
import agent, sql_tools
sql_tools.build()
CASES = [("What's the total order amount for customers in Bangalore?", "2300"),
         ("How many customers are in Pune?", "1"),
         ("What is the largest single order amount?", "1200"),
         ("Total of all orders?", "3750"),
         ("Which city has the most customers?", "Bengaluru")]
SQL = {  # a reference query per case, standing in for what a good model writes, to check the tool and the expected answers
    0: "SELECT SUM(o.amount) FROM orders o JOIN customers c ON o.customer = c.id WHERE c.city = 'Bengaluru'",
    1: "SELECT COUNT(*) FROM customers WHERE city = 'Pune'", 2: "SELECT MAX(amount) FROM orders",
    3: "SELECT SUM(amount) FROM orders", 4: "SELECT city FROM customers GROUP BY city ORDER BY COUNT(*) DESC"}
passed = 0
for i, (q, want) in enumerate(CASES):
    out = sql_tools.run_sql(SQL[i]); ok = want in out; passed += ok
    print(f"{'PASS' if ok else 'FAIL'}  {q:58} expected {want:9} got {out[:40]}")
print(f"\n{passed}/{len(CASES)}. Now point the agent at the same five questions and compare (step 3 shows how).")
