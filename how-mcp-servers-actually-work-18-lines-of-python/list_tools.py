"""Connects to server.py over stdio, like any MCP host would, prints what
tools/list returns, then calls one tool. No model involved, no API key."""
import asyncio, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER = StdioServerParameters(command=sys.executable, args=["server.py"])

async def main():
    async with stdio_client(SERVER) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            for t in (await session.list_tools()).tools:
                schema = t.input_schema
                args = {k: v["type"] for k, v in schema["properties"].items()}
                print(f"{t.name}: {t.description}")
                print(f"  required={schema['required']} properties={args}")
            result = await session.call_tool("search_notes", {"query": "deploy"})
            print("search_notes deploy ->", [c.text for c in result.content])

asyncio.run(main())
