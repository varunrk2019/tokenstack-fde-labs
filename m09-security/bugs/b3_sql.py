"""BUG 3: the customer id from the model is pasted into the SQL text."""


def orders_for(db, customer_id):
    return db.execute(f"select id from orders where customer = '{customer_id}'").fetchall()
