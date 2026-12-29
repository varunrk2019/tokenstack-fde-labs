"""PROBLEM 3 (25 min). Write each query as a SQL string. SQLite supports window functions.
Run: python3 -m pytest -q p3_sql"""
Q1 = ""   # total amount per city, highest first: (city, total)
Q2 = ""   # each customer's largest single order: (customer, max_amount), ordered by customer
Q3 = ""   # the top order per city (ties: smaller order id): (city, customer, amount), ordered by city. Use ROW_NUMBER.
Q4 = ""   # running total of amount per customer by date (same date: by order id): (customer, created, running_total), in that order
Q5 = ""   # customers with no order in March 2026: (customer), ordered by customer
