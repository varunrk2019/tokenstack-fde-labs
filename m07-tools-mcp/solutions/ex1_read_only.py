"""Exercise 1: least privilege by configuration. The same server, started read-only, simply has no write tool."""
import _path
from mcp_util import run_with_session


async def names(s):
    return [t.name for t in (await s.list_tools()).tools]

print("normal   :", run_with_session(names))
print("read-only:", run_with_session(names, env={"SHOPKART_READ_ONLY": "1"}))
print("\nGive a chat assistant for customers the read-only server; give the back-office agent, with human approval, the full one.")
print("A tool that doesn't exist can't be misused, whatever a prompt injection says.")
