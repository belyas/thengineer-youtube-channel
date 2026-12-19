"""Runs the subagent demo and writes results.json (every number the video shows comes from here).
Model = stub.py (scripted replies); the harness, subagent loops, thread pool and file reads are real.
Sizes are characters of JSON history (len(json.dumps(messages))), not tokens.
Run from the project root: .venv/bin/python src/videos/week-12/code/run.py"""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
out = subprocess.run([sys.executable, "demo.py"], cwd=HERE, capture_output=True, text=True, check=True).stdout
test = subprocess.run([sys.executable, "test_invoice.py"], cwd=os.path.join(HERE, "shop"), capture_output=True, text=True).stdout
solo, subs = out.split("== subagents ==")
num = lambda s: int(s.replace(",", ""))
def mode(s):
    return {"parent_reads": re.findall(r"^parent -> read_file (\S+)", s, re.M),
            "delegations": len(re.findall(r"^parent -> delegate", s, re.M)),
            "sub_reads": sorted(re.findall(r"^  sub -> read_file (\S+)", s, re.M)),  # subagents run in parallel: read order is a race
            "parent_last_request_chars": num(re.search(r"parent's last request: ([\d,]+)", s).group(1)),
            "requests": int(re.search(r"all requests: (\d+)", s).group(1)),
            "total_chars": num(re.search(r"all requests: \d+, ([\d,]+)", s).group(1))}
res = {"model": "stub (scripted replies)", "harness_py_lines": sum(1 for _ in open(os.path.join(HERE, "harness.py"))),
       "bug": re.search(r"FAIL (.+)", test).group(1), "answer": re.search(r"Answer: (.+)", out).group(1),
       "solo": mode(solo), "subagents": mode(subs)}
res["context_cut_pct"] = round(100 * (1 - res["subagents"]["parent_last_request_chars"] / res["solo"]["parent_last_request_chars"]))
res["total_chars_increase_pct"] = round(100 * (res["subagents"]["total_chars"] / res["solo"]["total_chars"] - 1))
open(os.path.join(HERE, "run.log"), "w").write(out + "\n" + test)  # raw output: line order varies run to run, so it stays out of results.json
json.dump(res, open(os.path.join(HERE, "results.json"), "w"), indent=2)
print(json.dumps(res, indent=1))
