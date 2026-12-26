"""Step 3. Acting on the user's behalf: instead of giving the agent a powerful service account, swap the user's token
for a short-lived token scoped to one tool (the idea behind OAuth token exchange). Worked with expiry and scope."""
import time
import idp


def exchange(user_token, tool, ttl=120):
    c = idp.verify(user_token)
    return idp.issue(c["sub"], c["groups"], ttl=ttl, scope=tool, act={"sub": "shopkart-agent"})


user_tok = idp.issue("meena@bank.example", ["support"], ttl=3600)
agent_tok = exchange(user_tok, "get_order")
c = idp.verify(agent_tok)
print(f"agent token: acts for {c['sub']}, as {c['act']['sub']}, scope={c['scope']}, lives {c['exp'] - c['iat']} s")


def call_tool(token, tool):
    c = idp.verify(token)
    if c.get("scope") != tool: return f"{tool}: REFUSED (token scoped to {c.get('scope')})"
    return f"{tool}: allowed for {c['sub']}"


print(call_tool(agent_tok, "get_order"))
print(call_tool(agent_tok, "create_refund"))
try:
    idp.verify(agent_tok, now=time.time() + 300); print("after 5 minutes: still valid")
except ValueError as e:
    print("after 5 minutes:", e)
print("""
Compare with one service account that can do everything: if a prompt injection fools the agent, it can do anything
that account can, for any customer. A scoped, short-lived, per-user token limits the damage to one tool, one user,
two minutes. Logs show both the user (sub) and the agent (act).""")
