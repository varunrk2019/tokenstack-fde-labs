"""Checks a model-written SQL query before it runs: one statement, SELECT only, allowed tables only, a row limit,
and run on a read-only connection as the last line of defence."""
import re, sqlite3

ALLOWED = {"customers", "orders"}


def check_sql(sql):
    s = sql.strip().rstrip(";")
    if ";" in s: return False, "more than one statement"
    if not re.match(r"(?is)^\s*select\b", s): return False, "only SELECT is allowed"
    if re.search(r"(?i)\b(insert|update|delete|drop|alter|attach|pragma|create)\b", s): return False, "write or admin keyword"
    tables = {t.lower() for t in re.findall(r"(?i)\b(?:from|join)\s+([a-z_][a-z0-9_]*)", s)}
    if not tables <= ALLOWED: return False, f"table not allowed: {sorted(tables - ALLOWED)}"
    return True, ""


def run_readonly(db_path, sql, max_rows=100):
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)            # the database itself refuses writes
    try:
        return con.execute(sql).fetchmany(max_rows)
    finally:
        con.close()
