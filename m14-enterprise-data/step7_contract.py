"""Step 7. A data contract: the agreed shape of data the AI system receives, checked on every batch. Bad rows go to
quarantine with a reason; the batch is refused if too many fail, so a broken upstream export can't quietly poison
the index."""
from datetime import date
from typing import Literal
from pydantic import BaseModel, Field, ValidationError, field_validator


class Order(BaseModel):
    id: str = Field(pattern=r"^ORD-\d{4}$")
    customer_id: str = Field(pattern=r"^C-\d{2}$")
    amount: int = Field(gt=0, le=500_000)
    status: Literal["delivered", "in_transit", "cancelled"]
    created: date

    @field_validator("created")
    @classmethod
    def not_future(cls, v):
        if v > date(2026, 12, 31): raise ValueError("date in the future")
        return v


batch = [{"id": "ORD-2001", "customer_id": "C-03", "amount": 1299, "status": "delivered", "created": "2026-11-02"},
         {"id": "ORD-2002", "customer_id": "C-3", "amount": 1299, "status": "delivered", "created": "2026-11-02"},
         {"id": "ORD-2003", "customer_id": "C-04", "amount": 0, "status": "delivered", "created": "2026-11-02"},
         {"id": "ORD-2004", "customer_id": "C-05", "amount": 899, "status": "shipped", "created": "2026-11-02"},
         {"id": "ORD-2005", "customer_id": "C-06", "amount": 499, "status": "in_transit", "created": "2027-03-01"},
         {"id": "ORD-2006", "customer_id": "C-07", "amount": 2499, "status": "cancelled", "created": "2026-12-01"}]
good, bad = [], []
for row in batch:
    try:
        good.append(Order(**row))
    except ValidationError as e:
        bad.append((row["id"], "; ".join(f"{err['loc'][0]}: {err['msg']}" for err in e.errors())))
for oid, why in bad: print(f"  quarantine {oid}: {why}")
rate = len(bad) / len(batch); limit = 0.2
print(f"\n{len(good)} good, {len(bad)} bad = {rate:.0%} failed; contract allows {limit:.0%}")
print("BATCH REFUSED: tell the data owner, keep yesterday's data live" if rate > limit else "batch accepted")
print("\n'shipped' isn't a status in the contract. Is it new upstream (add it, with a version bump) or a mistake? Ask.")
