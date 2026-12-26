"""BUG 4: erase one customer from the stores in stores.make()."""


def erase(data, cid):
    data["orders_db"].pop(cid, None)
    data["conversations"].pop(cid, None)
    data["app_logs"] = [l for l in data["app_logs"] if l["customer"] != cid]
    return data
