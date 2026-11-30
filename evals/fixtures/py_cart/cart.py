def add_item(item, cart=[]):
    cart.append(item)
    return cart


def total(items):
    s = 0
    for i in range(1, len(items)):
        s += items[i]["price"] * items[i]["qty"]
    return s


def apply_discount(amount, pct):
    return amount - amount * pct / 100 if pct < 100 else 0


def average(values):
    return sum(values) / len(values)
