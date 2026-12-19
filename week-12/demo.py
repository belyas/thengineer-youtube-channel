"""Runs the same task twice against the local stub (no API key): once with the
parent reading every file itself, once with two subagents. Prints what each
agent did and how many characters of history each request carried.
Usage: python demo.py"""
import json, os, threading
import anthropic
import harness, stub

real_execute = harness.execute
printing = threading.Lock()
def logged_execute(client, name: str, args: dict) -> str:
    who = "parent" if name == "delegate" or stub.MODE["parent"] == "solo" else "  sub"
    with printing:
        print(f"{who} -> {name} {next(iter(args.values()))[:48]}")
    return real_execute(client, name, args)
harness.execute = logged_execute

def size(body: dict) -> int:  # characters of conversation history sent
    return len(json.dumps(body["messages"]))

stub.start()
client = anthropic.Anthropic(api_key="stub", base_url="http://127.0.0.1:8768")
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "shop"))
for mode in ("solo", "subagents"):
    stub.MODE["parent"] = mode
    stub.REQUESTS.clear()
    print(f"\n== {mode} ==")
    print("Answer:", harness.agent(client, stub.TASK))
    parent = [b for k, b in stub.REQUESTS if k == mode]
    print(f"parent's last request: {size(parent[-1]):,} characters of history")
    print(f"all requests: {len(stub.REQUESTS)}, "
          f"{sum(size(b) for _, b in stub.REQUESTS):,} characters in total")
