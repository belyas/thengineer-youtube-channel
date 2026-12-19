"""Calls read_note with a name that doesn't exist on server.py (the 18 lines)
and on server_fixed.py (raises ToolError), and prints what the model would get."""
import asyncio, os, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def call(script: str):
    params = StdioServerParameters(command=sys.executable, args=[script])
    with open(os.devnull, "w") as quiet:
        async with stdio_client(params, errlog=quiet) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                r = await session.call_tool("read_note", {"name": "deploy-guide.md"})
                print(f"{script}: is_error={r.is_error} -> {r.content[0].text}")

asyncio.run(call("server.py"))
asyncio.run(call("server_fixed.py"))
