"""Small helpers so the step scripts stay short: start the server over stdio and run one async function against it."""
import asyncio, os, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HERE = os.path.dirname(os.path.abspath(__file__))


def run_with_session(fn, env=None):
    async def main():
        params = StdioServerParameters(command=sys.executable, args=[os.path.join(HERE, "shopkart_mcp.py")],
                                       env={**os.environ, **(env or {})})
        async with stdio_client(params) as (r, w):
            async with ClientSession(r, w) as s:
                await s.initialize()
                return await fn(s)
    return asyncio.run(main())


def text_of(result):
    return "\n".join(getattr(c, "text", "") for c in result.content)


def to_openai_tools(mcp_tools):
    """MCP tool list -> the 'tools' format OpenAI-compatible chat APIs (and Ollama) expect."""
    return [{"type": "function", "function": {"name": t.name, "description": t.description or "", "parameters": t.input_schema}}
            for t in mcp_tools]
