"""Exercise 1 solution: when a query returns nothing or NULL, map known synonyms in code and try again, and say
so in the answer. Fixes the 'Bangalore' miss from step 2 without trusting the model to remember."""
import os, re
import _path  # noqa: F401
from sqlguard import check_sql, run_readonly

DB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "shop.db")
SYNONYMS = {"bangalore": "Bengaluru", "bombay": "Mumbai", "madras": "Chennai", "new delhi": "Delhi"}


def run_with_repair(sql):
    rows = run_readonly(DB, sql)
    if rows and rows[0][0] is not None:
        return rows, None
    fixed = sql
    for wrong, right in SYNONYMS.items():
        fixed = re.sub(rf"'{wrong}'", f"'{right}'", fixed, flags=re.I)
    if fixed != sql and check_sql(fixed)[0]:
        return run_readonly(DB, fixed), f"retried with {fixed}"
    return rows, "no rows: tell the user plainly instead of answering"


sql = "SELECT AVG(o.amount) FROM orders o JOIN customers c ON c.id = o.customer_id WHERE c.city = 'Bangalore'"
print(run_with_repair(sql))
