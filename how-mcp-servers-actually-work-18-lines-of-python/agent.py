"""Runs mcp_harness.agent() with tools from server.py, against the local stub
(no API key). Usage: python agent.py "How do we deploy?" """
import asyncio, os, sys
import anthropic
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import mcp_harness, stub

real_execute = mcp_harness.execute
async def logged_execute(session, name: str, args: dict) -> dict:
    print(f"-> {name} {next(iter(args.values()), '')}")
    result = await real_execute(session, name, args)
    tag = "   is_error: " if result["is_error"] else "   "
    print(tag + result["content"].replace("\n", " | ")[:60])
    return result
mcp_harness.execute = logged_execute

async def main(task: str):
    here = os.path.dirname(os.path.abspath(__file__))
    quiet = open(os.devnull, "w")  # hide the server's tracebacks
    stub.start()
    client = anthropic.AsyncAnthropic(api_key="stub", base_url="http://127.0.0.1:8767")
    server = StdioServerParameters(command=sys.executable,
                                    args=["server.py"], cwd=here)
    async with stdio_client(server, errlog=quiet) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            answer = await mcp_harness.agent(client, session, task)
    print("Answer:", answer)
    print("requests sent:", len(stub.REQUESTS))
    print("tools the model saw:", [t["name"] for t in stub.REQUESTS[0]["tools"]])

asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "How do we deploy?"))
