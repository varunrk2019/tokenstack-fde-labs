"""A small sales database and a guarded read-only SQL tool."""
import os, re, sqlite3
HERE = os.path.dirname(os.path.abspath(__file__)); DB = os.path.join(HERE, "data", "shop.db")


def build():
    if os.path.exists(DB): os.remove(DB)
    c = sqlite3.connect(DB)
    c.executescript("""CREATE TABLE customers(id TEXT PRIMARY KEY, name TEXT, city TEXT);
    CREATE TABLE orders(id TEXT PRIMARY KEY, customer TEXT, amount INTEGER);
    INSERT INTO customers VALUES ('C1','Asha','Bengaluru'),('C2','Ravi','Pune'),('C3','Meena','Bengaluru'),('C4','Arjun','Mumbai');
    INSERT INTO orders VALUES ('O1','C1',1200),('O2','C3',800),('O3','C2',500),('O4','C1',300),('O5','C4',950);""")
    c.commit(); c.close()


def run_sql(sql):
    s = sql.strip().rstrip(";")
    if ";" in s or not re.match(r"(?is)^\s*select\b", s) or re.search(r"(?i)\b(insert|update|delete|drop|alter|attach|pragma)\b", s):
        return "BLOCKED: only one read-only SELECT is allowed"
    c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        rows = c.execute(s + " LIMIT 50").fetchall()
    except sqlite3.Error as e:
        return f"ERROR: {e}"
    finally:
        c.close()
    return f"{len(rows)} rows: {rows}"


SCHEMA = [{"type": "function", "function": {"name": "run_sql", "description": "Run one read-only SQLite SELECT. Tables: customers(id, name, city), orders(id, customer, amount).",
                                            "parameters": {"type": "object", "properties": {"sql": {"type": "string"}}, "required": ["sql"]}}}]
