"""BUG 2: 'reason' is free text, so a typo or an invented reason passes validation."""
from pydantic import BaseModel, Field


class RefundArgs(BaseModel):
    order_id: str = Field(pattern=r"^ORD-\d{4}$")
    amount: int = Field(gt=0)
    reason: str
