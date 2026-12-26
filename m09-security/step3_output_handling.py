"""Step 3. Model output is untrusted input to the rest of your system: SQL, HTML, shell. Two classic holes and their fixes."""
import html, sqlite3

db = sqlite3.connect(":memory:")
db.execute("create table orders(id text, customer text, amount int)")
db.executemany("insert into orders values (?,?,?)", [("ORD-1001", "C-01", 1299), ("ORD-1002", "C-02", 7999), ("ORD-1003", "C-03", 15500)])

model_filter = "C-01' OR '1'='1"          # what a fooled model (or a user through it) might produce as a 'customer id'
unsafe = f"select id, amount from orders where customer = '{model_filter}'"
print("UNSAFE query built with an f-string:\n   ", unsafe)
print("   returns:", db.execute(unsafe).fetchall(), " <- every customer's orders")

safe = db.execute("select id, amount from orders where customer = ?", (model_filter,)).fetchall()
print("SAFE parameterised query returns:", safe, " <- nothing, because no customer has that odd id")

ALLOWED_SORT = {"amount", "id"}
sort = "amount; drop table orders"
col = sort if sort in ALLOWED_SORT else "id"
print(f"Column names can't be parameters, so allow-list them: asked {sort!r}, used {col!r}\n")

reply = 'Your order is late. <img src=x onerror="alert(document.cookie)">'
print("Model reply shown in a web chat:")
print("   raw    :", reply)
print("   escaped:", html.escape(reply))
print("\nRules: parameterise queries, allow-list identifiers, escape before rendering, and never run model-written code")
print("or shell commands outside a sandbox with no network and no secrets.")
