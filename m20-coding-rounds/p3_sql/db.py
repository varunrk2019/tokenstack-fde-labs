import sqlite3
def make():
    c = sqlite3.connect(":memory:")
    c.executescript("""
    CREATE TABLE customers(id TEXT PRIMARY KEY, city TEXT, signup DATE);
    CREATE TABLE orders(id INTEGER PRIMARY KEY, customer TEXT, amount INTEGER, created DATE);
    INSERT INTO customers VALUES ('C1','Bengaluru','2026-01-05'),('C2','Pune','2026-01-20'),('C3','Bengaluru','2026-02-02'),('C4','Mumbai','2026-02-15'),('C5','Pune','2026-03-01');
    INSERT INTO orders(customer,amount,created) VALUES
     ('C1',500,'2026-01-06'),('C1',700,'2026-02-10'),('C1',300,'2026-03-03'),('C2',1200,'2026-01-21'),('C3',400,'2026-02-03'),
     ('C3',900,'2026-03-15'),('C4',250,'2026-02-16'),('C2',800,'2026-03-02'),('C5',650,'2026-03-05'),('C3',100,'2026-03-20');""")
    return c
