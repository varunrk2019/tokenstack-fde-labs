"""Step 2. Look at the MCP server from the outside: what tools, resources and prompts does it offer?"""
from mcp_util import run_with_session


async def show(s):
    tools = (await s.list_tools()).tools
    print(f"{len(tools)} tools:")
    for t in tools:
        props = t.input_schema.get("properties", {})
        print(f"   {t.name}({', '.join(props)})\n      {t.description.splitlines()[0]}")
    res = (await s.list_resources()).resources
    print(f"\n{len(res)} resource(s): {[str(r.uri) for r in res]}")
    prompts = (await s.list_prompts()).prompts
    print(f"{len(prompts)} prompt(s): {[p.name for p in prompts]}")


run_with_session(show)
print("\nTools = things the model can DO. Resources = things an app can READ. Prompts = ready-made instructions a user picks.")
print("To use it from Claude Desktop, add it to claude_desktop_config.json (see README).")
