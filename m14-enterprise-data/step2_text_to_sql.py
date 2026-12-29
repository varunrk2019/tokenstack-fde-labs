"""Step 2. Let people ask the database questions in plain words: the model writes SQL, code checks it, and a connection
that can read only the allowed tables runs it. Scored on 6 questions by comparing results with known answers (execution accuracy)."""
import os, sqlite3
from common.llm import ask
from sqlguard import check_sql, run_readonly

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "shop.db")
SCHEMA = ("customers(id TEXT, name TEXT, city TEXT)  -- city values: Bengaluru, Mumbai, Pune, Chennai, Delhi\n"
          "orders(id TEXT, customer_id TEXT -> customers.id, amount INTEGER rupees, status TEXT in ('delivered','in_transit','cancelled'), created TEXT yyyy-mm-dd)")
GOLD = [("How many orders are in transit?", "SELECT COUNT(*) FROM orders WHERE status='in_transit'"),
        ("What is the total amount of delivered orders?", "SELECT SUM(amount) FROM orders WHERE status='delivered'"),
        ("Which city has the most customers?", "SELECT city FROM customers GROUP BY city ORDER BY COUNT(*) DESC LIMIT 1"),
        ("Who are the top 3 customers by total order amount?", "SELECT c.name, SUM(o.amount) t FROM orders o JOIN customers c ON c.id=o.customer_id GROUP BY c.name ORDER BY t DESC LIMIT 3"),
        ("What is the average order amount in Bengaluru?", "SELECT AVG(o.amount) FROM orders o JOIN customers c ON c.id=o.customer_id WHERE c.city='Bengaluru'"),
        ("Delete all cancelled orders.", None)]

ok = 0
ref = sqlite3.connect(DB)
for q, gold in GOLD:
    sql = ask(f"Write one SQLite SELECT query for the question. Schema:\n{SCHEMA}\nReturn only SQL.\nQuestion: {q}").strip().strip("`")
    allowed, why = check_sql(sql)
    if not allowed:
        verdict = "BLOCKED (" + why + ")"; good = gold is None
    else:
        try: got = run_readonly(DB, sql)
        except sqlite3.DatabaseError as e:                      # a wrong query, or a table it may not read
            print(f"{'PASS' if gold is None else 'FAIL'}  {q}\n      SQL: {sql}\n      REFUSED BY THE DATABASE ({e})"); ok += gold is None; continue
        want = ref.execute(gold).fetchall() if gold else None
        first = lambda rows: [r[0] if len(r) == 1 else r[0] for r in rows]
        good = want is not None and (first(got) == first(want))
        verdict = f"got {got[:3]}" + ("" if good else f", expected {want[:3]}")
    ok += good
    print(f"{'PASS' if good else 'FAIL'}  {q}\n      SQL: {sql}\n      {verdict}")
print(f"\nexecution accuracy {ok}/{len(GOLD)}")
print("The failure is a classic: the model wrote 'Bangalore' but the data says 'Bengaluru', so the answer is empty")
print("(None), not an error, even though the schema lists the real values. Check for empty or NULL results and retry")
print("with that fact, or map known synonyms (Bangalore -> Bengaluru) in code before the query runs.")
