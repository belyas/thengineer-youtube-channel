"""Runs the demo end to end and writes results.json (every number the video shows comes from here).
Model = stub.py (scripted replies); memory files, commands, crash and harness are real.
Raw output of each run goes to run.log, which isn't compared.
Run from this folder: pip install -r requirements.txt && python3 run.py"""
import json, os, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
env = {k: v for k, v in os.environ.items() if k != "APP_ENV"}
env["PATH"] = os.path.dirname(sys.executable) + os.pathsep + env["PATH"]  # `python` inside the demo = this venv
def run(args, answers=""):
    return subprocess.run([sys.executable, *args], cwd=HERE, env=env, input=answers, capture_output=True, text=True, check=True).stdout
shutil.rmtree(os.path.join(HERE, "shop", "memory"), ignore_errors=True)
first, second, limits = run(["agent.py", "Run the tests"], "y\n" * 6), run(["agent.py", "Run the tests"], "y\n" * 6), run(["limits.py"])
n = lambda pat, s: int(re.search(pat, s).group(1))
res = {
    "model": "stub (scripted replies)",
    "memory_py_lines": sum(1 for _ in open(os.path.join(HERE, "memory.py"))),
    "session1": {"index": "(empty)", "crashed": "KeyError: 'APP_ENV'" in first, "saved_note": "-> save_memory tests.md" in first,
                 "requests": n(r"requests sent: (\d+)", first), "tools": re.findall(r"-> (\w+ .+)", first)},
    "session2": {"read_note": "-> read_memory tests.md" in second, "crashed": "KeyError" in second,
                 "requests": n(r"requests sent: (\d+)", second), "tools": re.findall(r"-> (\w+ .+)", second)},
    "limits": {"refused": re.findall(r"refused: (\S+)", limits), "index_lines_after_two_saves": n(r"index lines: (\d+)", limits),
               "saved": n(r"notes saved: (\d+)", limits), "loaded": n(r"loaded: (\d+)", limits),
               "tests_md_still_loaded": "still in the loaded index: True" in limits},
    "saved_index": open(os.path.join(HERE, "shop", "memory", "MEMORY.md")).read().strip(),
    "saved_note": open(os.path.join(HERE, "shop", "memory", "tests.md")).read().strip().split("\n", 1)[1],
}
res["limits"]["forgotten"] = res["limits"]["saved"] - res["limits"]["loaded"]
open(os.path.join(HERE, "run.log"), "w").write("\n".join([first, second, limits]))
json.dump(res, open(os.path.join(HERE, "results.json"), "w"), indent=2)
print(json.dumps(res, indent=1))
