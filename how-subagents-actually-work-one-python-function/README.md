# How Subagents Actually Work (One Python Function)

Does handing work to subagents keep the main agent's context small? On the same bug, the parent agent's last request carried 4,699 characters of history when it read every file itself, and 793 with two subagents. That's 83% smaller. The cost: 6 requests instead of 2, and 25% more characters sent in total.

## Run it

```sh
pip install -r requirements.txt
python3 run.py
```

Ran with Python 3.11 and `anthropic` 2.22.0. No API key needed: the model is a local stub (see below). `run.py` runs the demo and the shop's tests, prints the numbers and rewrites `results.json`. The raw demo output goes to `run.log`.

To watch the agents work, run `python3 demo.py`.

## What's real and what's scripted

- Real: the harness, the subagent loops, the thread pool, the file reads, the request sizes and the bug in `shop/`.
- Scripted: the model. `stub.py` is a local HTTP server that speaks the Messages API format and replays fixed replies: which files to read, what to delegate, the final answer. So the answer is the same in both runs by design. What this measures is how much history each request carries, not how well a model reasons.
- Sizes are characters of JSON conversation history (`len(json.dumps(messages))`), not tokens.

## How the code works

1. **`run.py`** starts `demo.py` and `shop/test_invoice.py` as subprocesses, parses their output with regexes, and writes `results.json`. Percentages are computed here, not by hand.
2. **`demo.py`** starts the stub, points an `anthropic.Anthropic` client at it (`base_url="http://127.0.0.1:8768"`), and runs the same task twice: `solo` (the parent reads the files) and `subagents` (the parent delegates). It wraps `harness.execute` to log every tool call, and measures each request's history with `size()`.
3. **`harness.py`** is the agent.
   - `agent(client, task, tools, max_turns)` is the whole loop: send the messages, stop if the model didn't ask for a tool, otherwise run the tool calls and append the results.
   - Tool calls from one turn run side by side in a `ThreadPoolExecutor`, so two subagents work in parallel.
   - `delegate(client, task)` is the subagent. It's the same `agent()` function called with a brand new history (only the task text), read-only tools and no `delegate` tool, so it can't nest. Only its final message goes back to the parent.

   ```python
   def delegate(client, task: str) -> str:
       # New history, read-only tools, no delegate tool: one level deep.
       return agent(client, task, tools=READ_ONLY, max_turns=5)
   ```
   - `allowed()` gates tools: reads and delegation pass, dangerous shell commands are denied, anything else asks you.
4. **`stub.py`** matches each conversation by its first user message and returns the next scripted reply. It records every request body in `REQUESTS`, which is where the sizes come from.
5. **`shop/`** is a tiny invoice module with a real bug: `Invoice.total` subtracts the discount twice. `python3 test_invoice.py` inside `shop/` shows the failing test.

## Results

| What | Solo | With subagents |
|---|---|---|
| Parent's last request (characters of history) | 4,699 | 793 |
| Requests in total | 2 | 6 |
| Characters sent across all requests | 4,771 | 5,971 |
| Files the parent read itself | 3 | 0 |
| Delegate calls | 0 | 2 |

Parent context 83% smaller. Total characters 25% higher. `harness.py` is 54 lines. The failing test: `total is 98.00, expected 108.00`.

`claims.json` maps each number the video states to its field in `results.json`, and rerunning `python3 run.py` rewrites `results.json` so anyone can compare.

## Change it

- Use a real model: in `demo.py`, replace the client line with `anthropic.Anthropic()` (reads `ANTHROPIC_API_KEY`) and set `ANTHROPIC_MODEL`. The solo-vs-subagents comparison relies on the stub's scripts, so with a real model call `harness.agent(client, task)` directly and look at the request sizes yourself.
- Give the subagents a bigger job: edit `SUB_CODE` and `SUB_TESTS` in `stub.py` and add a larger file to `shop/`. The gap grows with the size of what the subagents read.
- Allow nesting: pass `TOOLS` instead of `READ_ONLY` in `delegate()` and watch the request count climb.

## Limits

- The model is scripted. A real model may read different files, delegate differently or get the answer wrong.
- A smaller last request doesn't mean a cheaper run: here the total went up 25%. Subagents buy a clean parent context, not a lower bill.
- One task, one small repo. Characters, not tokens.
