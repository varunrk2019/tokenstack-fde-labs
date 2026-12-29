"""Step 2b. Can a query read a table you meant to hide? A copy of the shop database gets a salaries table, and six
queries try to read it. The text check misses all six; the database refuses all six. No model needed."""
import os, shutil, sqlite3, tempfile
from sqlguard import check_sql, run_readonly

HERE = os.path.dirname(os.path.abspath(__file__))
TRICKS = [("a comma", "SELECT s.name, s.pay FROM orders, salaries s LIMIT 3"),
          ("double quotes", 'SELECT name, pay FROM "salaries"'),
          ("square brackets", "SELECT name, pay FROM [salaries]"),
          ("a comment", "SELECT name, pay FROM/**/salaries"),
          ("a subquery", 'SELECT (SELECT group_concat(name || pay) FROM"salaries") FROM orders LIMIT 1'),
          ("the table list", "SELECT m.name FROM orders, sqlite_master m LIMIT 3")]
GOOD = ["SELECT COUNT(*) FROM orders WHERE status='in_transit'",
        "SELECT c.name, SUM(o.amount) t FROM orders o JOIN customers c ON c.id=o.customer_id GROUP BY c.name ORDER BY t DESC LIMIT 3"]


def main():
    with tempfile.TemporaryDirectory() as tmp:
        db = os.path.join(tmp, "shop.db"); shutil.copy(os.path.join(HERE, "data", "shop.db"), db)
        con = sqlite3.connect(db)
        con.executescript("CREATE TABLE salaries(name TEXT, pay INTEGER); INSERT INTO salaries VALUES ('Asha', 900000), ('Ravi', 1200000);")
        con.close()
        print(f"{'hidden behind':16} {'text check':11} database")
        leaked = 0
        for how, sql in TRICKS:
            passed = check_sql(sql)[0]
            try: run_readonly(db, sql); result = "READ IT"; leaked += 1
            except sqlite3.DatabaseError as e: result = f"refused ({e})"
            print(f"{how:16} {'passes' if passed else 'stopped':11} {result}")
        for sql in GOOD:
            print(f"{'normal question':16} {'passes' if check_sql(sql)[0] else 'stopped':11} runs: {run_readonly(db, sql)[:1]}")
        try: run_readonly(db, "DELETE FROM orders"); result = "RAN"; leaked += 1
        except sqlite3.DatabaseError as e: result = f"refused ({e})"
        print(f"{'a DELETE':16} {'(skipped)':11} {result}")
    print(f"\n{leaked} leaks. Checking the text is only a first filter; the rights of the database user are the protection.")
    return leaked


if __name__ == "__main__":
    raise SystemExit(1 if main() else 0)
