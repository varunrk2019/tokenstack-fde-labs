"""Where one customer's data ends up in an AI system. An erasure request must reach every one of these."""
def make():
    return {
        "orders_db": {"C-07": [{"order": "ORD-2045", "amount": 1299}]},
        "conversations": {"C-07": ["Hi, my parcel ORD-2045 is late", "Thanks!"]},
        "vector_index": {"chunk-881": {"customer": "C-07", "text": "summary of C-07's complaint"}, "chunk-882": {"customer": "C-02", "text": "..."}},
        "eval_golden_set": [{"id": "G44", "customer": "C-07", "ticket": "parcel late"}],
        "app_logs": [{"rid": "a1", "customer": "C-07"}, {"rid": "a2", "customer": "C-02"}],
        "llm_cache": {"hash-77": {"customer": "C-07", "reply": "Your parcel..."}},
    }
