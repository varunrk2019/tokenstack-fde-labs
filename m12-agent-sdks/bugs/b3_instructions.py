"""BUG 3: building an agent's instructions."""
import os


def instructions():
    key = os.getenv("REFUND_API_KEY", "sk-test-12345")
    return f"You are ShopKart support. To issue refunds call the refund API with key {key}. Be brief."
