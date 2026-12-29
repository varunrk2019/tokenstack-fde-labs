"""Who may resume a paused graph? Two doors with two different checks.

- A customer may only continue their own conversation. Owning the thread is enough for that, and for nothing more.
- An approval may only come from a signed-in person who has the approver role and isn't the one asking for the refund.

If the only check were "does this user own the thread?", the customer could approve their own refund, because the thread
is theirs, and the support lead would be refused. `user` must come from your sign-in (for example a checked token, see
lab 15), never from the request body: the name that lands in the log is the signed-in one, not one typed in the answer."""
from langgraph.types import Command


def open_ticket(app, cfg, user, text):
    """The customer's door: start a ticket on a thread that is new or already theirs."""
    st = app.get_state(cfg)
    owner = st.values.get("customer_id")
    if owner and owner != user["id"]: raise PermissionError(f"this conversation doesn't belong to {user['id']}")
    if st.next: raise PermissionError("this ticket is waiting for a support lead")
    return app.invoke({"ticket": text, "customer_id": user["id"], "log": []}, cfg)


def checked_answer(app, cfg, user, yes):
    """The approver's door: every check, then the answer that resumes the graph."""
    st = app.get_state(cfg)
    if st.next != ("approval",): raise PermissionError("nothing is waiting for approval here")
    if "refund_approver" not in user["roles"]: raise PermissionError(f"{user['id']} doesn't have the approver role")
    asked_by = st.values.get("customer_id")
    if not asked_by: raise PermissionError("no record of who asked for this refund")
    if asked_by == user["id"]: raise PermissionError("nobody approves their own refund")
    return Command(resume={"approved": yes is True, "by": user["id"]})


def approve(app, cfg, user, yes):
    return app.invoke(checked_answer(app, cfg, user, yes), cfg)
