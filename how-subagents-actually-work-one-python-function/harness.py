"""A small agent harness (40 lines in its plain form), plus subagents: a delegate tool that runs a
fresh, read-only agent loop and returns only its final answer."""
import os, pathlib, subprocess
from concurrent.futures import ThreadPoolExecutor

MODEL = os.environ.get("ANTHROPIC_MODEL", "your-model-id")
DENY = ("rm ", "sudo ", "git push", "curl ")
SPEC = {"read_file": ("Read a text file in the repo", "path"),
        "run": ("Run a shell command in the repo", "cmd"),
        "delegate": ("Hand a self-contained task to a subagent", "task")}
TOOLS = [{"name": name, "description": about, "input_schema": {
    "type": "object", "required": [arg],
    "properties": {arg: {"type": "string"}}}}
    for name, (about, arg) in SPEC.items()]
READ_ONLY = [t for t in TOOLS if t["name"] == "read_file"]

def allowed(name: str, args: dict) -> bool:
    if name in ("read_file", "delegate"):
        return True  # read-only, or a read-only subagent: allow
    if args["cmd"].startswith(DENY):
        return False  # dangerous: deny
    return input(f"run `{args['cmd']}`? [y/N] ") == "y"  # ask

def delegate(client, task: str) -> str:
    # New history, read-only tools, no delegate tool: one level deep.
    return agent(client, task, tools=READ_ONLY, max_turns=5)

def execute(client, name: str, args: dict) -> str:
    if not allowed(name, args):
        return "Denied by the harness. Try another way."
    if name == "delegate":
        return delegate(client, args["task"])
    if name == "read_file":
        return pathlib.Path(args["path"]).read_text()[:4000]
    out = subprocess.run(args["cmd"], shell=True, capture_output=True,
                         text=True, timeout=30)
    return (out.stdout + out.stderr)[-4000:]  # keep context small

def agent(client, task: str, tools=TOOLS, max_turns: int = 10) -> str:
    messages = [{"role": "user", "content": task}]
    for _ in range(max_turns):
        msg = client.messages.create(model=MODEL, max_tokens=2048,
                                     tools=tools, messages=messages)
        messages.append({"role": "assistant", "content": msg.content})
        if msg.stop_reason != "tool_use":
            return "".join(b.text for b in msg.content if b.type == "text")
        calls = [b for b in msg.content if b.type == "tool_use"]
        with ThreadPoolExecutor() as pool:  # subagents run side by side
            outs = pool.map(lambda b: execute(client, b.name, b.input),
                            calls)
        messages.append({"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": b.id, "content": out}
            for b, out in zip(calls, outs)]})
    return f"Stopped after {max_turns} turns."
