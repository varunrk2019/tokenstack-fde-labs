"""Step 8: structured output. A JSON Schema can force the model's output shape (constrained decoding)."""
import json
from common.llm import ollama_chat

SCHEMA = {"type": "object", "properties": {
    "vendor": {"type": "string"}, "amount": {"type": "number"},
    "currency": {"type": "string", "enum": ["INR", "USD", "EUR"]}, "due_date": {"type": "string"}},
    "required": ["vendor", "amount", "currency", "due_date"]}
TEXT = "Hi, Kestrel Foods here. Our invoice for 48,250 rupees is due on 15 January 2027. Thanks!"
msg = [{"role": "user", "content": f"Extract vendor, amount, currency and due date as JSON.\n\n{TEXT}"}]

free = ollama_chat(msg, options={"temperature": 0})["message"]["content"]
print("WITHOUT a schema:\n", free[:300])
forced = ollama_chat(msg, options={"temperature": 0}, format=SCHEMA)["message"]["content"]
print("\nWITH the schema:\n", forced)
data = json.loads(forced)
print("\nParsed fine. amount is a", type(data["amount"]).__name__, "and currency is one of the allowed values:", data["currency"])
print("The schema guarantees the SHAPE. It does not guarantee the values are right: still validate them.")
