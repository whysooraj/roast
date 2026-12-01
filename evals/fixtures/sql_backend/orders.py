def get_user_orders(db, user_id):
    q = f"SELECT id, total FROM orders WHERE user_id = {user_id}"
    orders = db.execute(q).fetchall()
    out = []
    for o in orders:
        items = db.execute("SELECT * FROM items WHERE order_id = ?", (o[0],)).fetchall()
        out.append({"id": o[0], "items": items})
    return out

def transfer_credit(db, src, dst, amount):
    db.execute("UPDATE accounts SET bal = bal - ? WHERE id = ?", (amount, src))
    db.execute("UPDATE accounts SET bal = bal + ? WHERE id = ?", (amount, dst))
