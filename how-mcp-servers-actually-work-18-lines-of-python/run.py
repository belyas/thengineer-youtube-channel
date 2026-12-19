"""Runs the whole MCP experiment and writes results.json.

list_tools.py, agent.py and errors.py each run as their own process (server.py is started
over stdio by each of them). Their printed output is parsed into results.json; the raw text
goes to run.log, which is not compared. The agent's model is stub.py (scripted replies);
the MCP server, client and every tool call are real.

Usage, from this folder: python3 run.py"""
import ast, json, os, re, subprocess, sys
from importlib.metadata import version

import stub

HERE = os.path.dirname(os.path.abspath(__file__))
run = lambda *a: subprocess.run([sys.executable, *a], cwd=HERE, capture_output=True, text=True, check=True).stdout
tools, agent, errors = run("list_tools.py"), run("agent.py", "How do we deploy?"), run("errors.py")

listed = [{"name": n, "description": d} for n, d in re.findall(r"^(\w+): (.+)$", tools, re.M)]
hits = sorted(ast.literal_eval(re.search(r"search_notes deploy -> (\[.*\])", tools).group(1)))  # glob order varies by filesystem
res = {
    "model": f"stub ({len(stub.SCRIPT)} scripted replies)",
    "stub_replies": len(stub.SCRIPT),
    "mcp_version": version("mcp"),
    "server_py_lines": sum(1 for _ in open(os.path.join(HERE, "server.py"))),
    "tool_count": len(listed),
    "tools": listed,
    "search_deploy": str(hits),
    "search_deploy_hits": len(hits),
    "agent": {"calls": re.findall(r"^-> (.+)$", agent, re.M), "error": re.search(r"is_error: (.+)", agent).group(1),
              "answer": re.search(r"Answer: (.+)", agent).group(1), "requests": int(re.search(r"requests sent: (\d+)", agent).group(1))},
    "errors": {"plain": re.search(r"server.py: is_error=True -> (.+)", errors).group(1),
               "tool_error": re.search(r"server_fixed.py: is_error=True -> (.+)", errors).group(1)},
}
with open(os.path.join(HERE, "results.json"), "w") as f:
    json.dump(res, f, indent=2)
with open(os.path.join(HERE, "run.log"), "w") as f:
    f.write(f"--- list_tools.py\n{tools}\n--- agent.py\n{agent}\n--- errors.py\n{errors}")
print(json.dumps(res, indent=1))
