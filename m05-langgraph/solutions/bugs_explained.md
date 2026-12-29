# Lab 5 bugs, explained

**b1_reducer.** A plain `list` field is replaced by whatever the last node returns, so node b's `["b ran"]` overwrites node a's entry. Fix: `log: Annotated[list, operator.add]`, which tells LangGraph to add lists together. Messages use `add_messages` for the same reason.

**b2_guard.** The model's choice went straight into routing. An unknown name ("refund_now") is not a node, and a model that keeps answering "orders" loops until the recursion limit. Fix: check the choice against the allowed workers, fall back to a safe default, and force FINISH at the turn limit. Code owns control flow; the model only suggests.

**b3_side_effect.** On resume, LangGraph runs the interrupted node again from its first line. The payment before `interrupt()` ran once at the pause and once at the resume: Rs 7,999 paid twice. Fix: pay only after the approval, ideally in a separate node, and give the payment an idempotency key so any retry or replay is harmless.

**b4_thread.** The thread id is the key for all saved state. With one shared id, customer C-06's ticket resumes customer C-02's paused refund. Fix: one thread per conversation, for example `f"{customer_id}:{ticket_id}"`, and check the signed-in user owns the thread before continuing their conversation. Owning a thread is not permission to approve: the customer owns it too. See `approvals.py` for the approver's checks (role, not the requester, name taken from the sign-in).
