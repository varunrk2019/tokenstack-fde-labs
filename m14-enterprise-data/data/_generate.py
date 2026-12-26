"""Makes the lab's messy enterprise data (fixed seed)."""
import json, os, random, sqlite3
R = random.Random(11); here = os.path.dirname(os.path.abspath(__file__))
cities = ["Bengaluru", "Mumbai", "Pune", "Chennai", "Delhi"]
names = ["Asha Rao", "Ravi Kumar", "Meena Iyer", "Arjun Shah", "Fatima Khan", "Vikram Singh", "Priya Nair", "Rahul Gupta", "Sneha Das", "Karan Mehta",
         "Divya Pillai", "Anil Joshi"]
db = sqlite3.connect(os.path.join(here, "shop.db")); db.executescript("drop table if exists customers; drop table if exists orders;"
    "create table customers(id text primary key, name text, city text);"
    "create table orders(id text primary key, customer_id text, amount integer, status text, created text);")
for i, n in enumerate(names):
    db.execute("insert into customers values (?,?,?)", (f"C-{i + 1:02d}", n, cities[i % 5] if i < 10 else "Bengaluru"))
for k in range(60):
    db.execute("insert into orders values (?,?,?,?,?)", (f"ORD-{2000 + k}", f"C-{R.randint(1, 12):02d}", R.choice([499, 1299, 2499, 7999, 15500, 899]),
               R.choice(["delivered", "delivered", "in_transit", "cancelled"]), f"2026-{R.randint(9, 12):02d}-{R.randint(1, 28):02d}"))
db.commit()
# a messy export from an old billing system
rows = ["invoice_no,customer,inv_date,amount,currency",
        "INV-001,Asha Rao,03/11/2026,\"1,23,456.00\",INR", "INV-002,ravi kumar ,2026-11-05,7999,INR", "INV-003,Meena Iyer,11/12/2026,\"₹ 2,499\",INR",
        "INV-004,Arjun Shah,05-11-2026,1299.5,inr", "INV-005,Fatima Khan,2026/11/07,,INR", "INV-006,Vikram Singh,31/11/2026,899,INR",
        "INV-007,Priya Nair,07/11/2026,\"12,345\",USD", "INV-008,R. Gupta,08/11/2026,15500,INR", "INV-009,Sneha Das,09/11/2026,-499,INR"]
open(os.path.join(here, "billing_export.csv"), "w").write("\n".join(rows) + "\n")
# a fixed-width record file from a mainframe: id(8) name(20) balance in paise(12) status(1)
recs = [("C-01", "ASHA RAO", 12345600, "A"), ("C-02", "RAVI KUMAR", 799900, "A"), ("C-03", "MEENA IYER", 0, "C")]
open(os.path.join(here, "mainframe.dat"), "w").write("".join(f"{a:<8}{b:<20}{c:>012d}{d}\n" for a, b, c, d in recs))
# CRM list to match against billing names
crm = [{"crm_id": "CRM-1", "name": "Asha Rao", "city": "Bengaluru"}, {"crm_id": "CRM-2", "name": "Ravi Kumar", "city": "Mumbai"},
       {"crm_id": "CRM-3", "name": "Rahul Gupta", "city": "Bengaluru"}, {"crm_id": "CRM-4", "name": "Rahul Gupte", "city": "Pune"},
       {"crm_id": "CRM-5", "name": "Fathima Khan", "city": "Chennai"}, {"crm_id": "CRM-6", "name": "Priya Nair", "city": "Pune"}]
json.dump(crm, open(os.path.join(here, "crm.json"), "w"), indent=1)
print("written")
