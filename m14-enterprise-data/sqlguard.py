"""Checks a model-written SQL query before it runs, in two layers that do different jobs:
1. check_sql: a quick first filter on the text (one statement, SELECT only, no write words). Text checks can be got
   round: a table name can hide behind a comma, quotes, a comment or a subquery. So it is never the real protection.
2. run_readonly: the database itself refuses. The connection can't write, and it may read the allowed tables and nothing
   else, however the query is spelled.
On Postgres or MySQL, layer 2 is a database user of its own for the model:
   GRANT SELECT ON customers, orders TO ai_reader;      -- and no rights on anything else
SQLite has no users, so here SQLite asks the function `only_allowed` before every table it is about to read."""
import re, sqlite3

ALLOWED = {"customers", "orders"}


def check_sql(sql):
    s = sql.strip().rstrip(";")
    if ";" in s: return False, "more than one statement"
    if not re.match(r"(?is)^\s*select\b", s): return False, "only SELECT is allowed"
    if re.search(r"(?i)\b(insert|update|delete|drop|alter|attach|pragma|create)\b", s): return False, "write or admin keyword"
    tables = {t.lower() for t in re.findall(r"(?i)\b(?:from|join)\s+([a-z_][a-z0-9_]*)", s)}
    if not tables <= ALLOWED: return False, f"table not allowed: {sorted(tables - ALLOWED)}"      # a helpful message, not a guard
    return True, ""


def only_allowed(action, table, column, database, source):
    """SQLite calls this while it prepares a query, once for each thing the query wants to do."""
    if action in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_FUNCTION): return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_READ and table.lower() in ALLOWED: return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY                                              # deny by default


def run_readonly(db_path, sql, max_rows=100):
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)            # the database itself refuses writes
    con.set_authorizer(only_allowed)                                      # and every table that isn't allowed
    try:
        return con.execute(sql).fetchmany(max_rows)
    finally:
        con.close()
