"""One session = one process. Run it twice from this folder: the second run
starts with an empty conversation but finds the note the first one saved.
Usage: python agent.py "Run the tests"     (forget everything: rm -r shop/memory)"""
import os, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "shop"))
import anthropic
import harness, memory, stub

real_execute = harness.execute
def logged_execute(name: str, args: dict) -> str:
    print(f"-> {name} {next(iter(args.values()))}")
    out = real_execute(name, args)
    if name == "run":
        print("  ", out.strip().splitlines()[-1])
    return out
harness.execute = logged_execute

print("memory index:", memory.load_index())
stub.start()
client = anthropic.Anthropic(api_key="stub", base_url="http://127.0.0.1:8770")
print("Answer:", harness.agent(client, sys.argv[1]))
print("requests sent:", len(stub.REQUESTS))
