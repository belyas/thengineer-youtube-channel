"""The agent loop from the subagents episode, with its tool list read from an MCP server (tools/list)
and every tool call sent through it (tools/call). Imported by agent.py."""
import os
from mcp import ClientSession

MODEL = os.environ.get("ANTHROPIC_MODEL", "your-model-id")

async def mcp_tools(session: ClientSession) -> list[dict]:
    listed = await session.list_tools()  # tools/list
    return [{"name": t.name, "description": t.description,
             "input_schema": t.input_schema} for t in listed.tools]

async def execute(session: ClientSession, name: str, args: dict) -> dict:
    result = await session.call_tool(name, args)  # tools/call
    text = "\n".join(c.text for c in result.content if c.type == "text")
    return {"content": text, "is_error": result.is_error}

async def agent(client, session, task: str, max_turns: int = 10) -> str:
    tools = await mcp_tools(session)
    messages = [{"role": "user", "content": task}]
    for _ in range(max_turns):
        msg = await client.messages.create(model=MODEL, max_tokens=2048,
                                           tools=tools, messages=messages)
        messages.append({"role": "assistant", "content": msg.content})
        if msg.stop_reason != "tool_use":
            return "".join(b.text for b in msg.content if b.type == "text")
        messages.append({"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": b.id,
             **await execute(session, b.name, b.input)}
            for b in msg.content if b.type == "tool_use"]})
    return f"Stopped after {max_turns} turns."
