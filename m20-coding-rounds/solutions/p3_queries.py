Q1 = "SELECT c.city, SUM(o.amount) AS total FROM orders o JOIN customers c ON c.id = o.customer GROUP BY c.city ORDER BY total DESC"
Q2 = "SELECT customer, MAX(amount) FROM orders GROUP BY customer ORDER BY customer"
Q3 = """SELECT city, customer, amount FROM (
          SELECT c.city, o.customer, o.amount, ROW_NUMBER() OVER (PARTITION BY c.city ORDER BY o.amount DESC, o.id) AS rn
          FROM orders o JOIN customers c ON c.id = o.customer) AS t WHERE rn = 1 ORDER BY city"""
Q4 = "SELECT customer, created, SUM(amount) OVER (PARTITION BY customer ORDER BY created, id) FROM orders ORDER BY customer, created, id"
Q5 = """SELECT id FROM customers WHERE id NOT IN (SELECT customer FROM orders WHERE created >= '2026-03-01' AND created < '2026-04-01')
        ORDER BY id"""
