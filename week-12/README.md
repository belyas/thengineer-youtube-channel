# Week 09 bonus code (the examples shown in the video)

Run from this folder. Python 3.12+ and `pip install anthropic` (ran with 2.20.0, Python 3.13).
No API key and no real model: `stub.py` is a local server that speaks the Messages API format and
replays scripted replies for the parent agent and for each subagent. The harness, the subagent loops,
the thread pool and the file reads are real; the model's decisions and answers are scripted.

| File | Shown in | Prints |
|---|---|---|
| harness.py | beats 13, 14, 18 | (week 08's 40-line harness plus a delegate tool, read-only subagents and a thread pool; 54 lines) |
| demo.py (+ stub.py, shop/) | beats 1, 6, 19, 21 | the same task twice. `== solo ==`: the parent reads 3 files, `parent's last request: 4,699 characters of history`, `all requests: 2, 4,771 characters in total`. `== subagents ==`: 2 delegate calls, the subagents read the files, `793 characters`, `all requests: 6, 5,971 characters in total` |
| shop/ | beat 6 | a small demo repo with a real bug: `cd shop && python test_invoice.py` prints `FAIL test_total_with_discount: total is 98.00, expected 108.00` |

    python demo.py
    python demo.py | grep -E "==|characters"

Sizes are characters of the JSON conversation history in each request (`len(json.dumps(messages))`),
not tokens. With a real model, the requests, the files it reads and the sizes will differ.

To run against the real API instead of the stub: in demo.py, replace the client line with
`anthropic.Anthropic()` (reads ANTHROPIC_API_KEY) and set ANTHROPIC_MODEL; demo.py's per-mode
comparison relies on the stub, so with a real model just call `harness.agent(client, task)`.

Sources and assumptions behind every number: ../sources-and-takes.md
