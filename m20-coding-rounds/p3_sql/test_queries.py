import db, queries as q
c = db.make()
run = lambda s: c.execute(s).fetchall()


def test_q1(): assert run(q.Q1) == [("Bengaluru", 2900), ("Pune", 2650), ("Mumbai", 250)]
def test_q2(): assert run(q.Q2) == [("C1", 700), ("C2", 1200), ("C3", 900), ("C4", 250), ("C5", 650)]
def test_q3(): assert run(q.Q3) == [("Bengaluru", "C3", 900), ("Mumbai", "C4", 250), ("Pune", "C2", 1200)]
def test_q4(): assert run(q.Q4)[:3] == [("C1", "2026-01-06", 500), ("C1", "2026-02-10", 1200), ("C1", "2026-03-03", 1500)]
def test_q4_two_orders_on_one_date():
    d = db.make(); d.execute("INSERT INTO orders(customer, amount, created) VALUES ('C1', 50, '2026-02-10')")
    assert [r[2] for r in d.execute(q.Q4).fetchall()[:4]] == [500, 1200, 1250, 1550]


def test_q5(): assert run(q.Q5) == [("C4",)]
