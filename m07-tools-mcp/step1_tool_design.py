"""Step 1. Tool design: the schema is the contract between the model and your code. Check every call against it."""
from typing import Literal
from pydantic import BaseModel, Field, ValidationError


class RefundRequest(BaseModel):
    order_id: str = Field(pattern=r"^ORD-\d{4}$", description="Order id like ORD-1002")
    amount: int = Field(gt=0, le=100000, description="Whole rupees")
    reason: Literal["return", "damaged", "late"]
    idempotency_key: str = Field(min_length=8)


print("The JSON Schema the model sees (generated from the class):")
import json
schema = RefundRequest.model_json_schema()
print(json.dumps({k: schema[k] for k in ("properties", "required")}, indent=1)[:900], "\n")

# Things models really send. Each is checked BEFORE any code runs.
attempts = [
    {"order_id": "ORD-1002", "amount": 7999, "reason": "damaged", "idempotency_key": "T2-damaged-1"},
    {"order_id": "1002", "amount": 7999, "reason": "damaged", "idempotency_key": "T2-damaged-1"},
    {"order_id": "ORD-1002", "amount": "7,999", "reason": "damaged", "idempotency_key": "T2-damaged-1"},
    {"order_id": "ORD-1002", "amount": 7999, "reason": "broken screen", "idempotency_key": "T2-damaged-1"},
    {"order_id": "ORD-1002", "amount": 7999, "reason": "damaged"},
]
for a in attempts:
    try:
        RefundRequest(**a)
        print("OK      ", a)
    except ValidationError as e:
        msgs = "; ".join(f"{'.'.join(map(str, x['loc']))}: {x['msg']}" for x in e.errors())
        print("REJECTED", a, "\n         ->", msgs)
print("\nSend that rejection text back to the model as the tool result. Most models fix the call on the next try.")
print("Rules: narrow tools, enums instead of free text, ids with a pattern, amounts as integers, and an idempotency key on writes.")
