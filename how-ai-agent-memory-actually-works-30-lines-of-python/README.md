# How AI Agent Memory Actually Works (30 Lines of Python)

Can an agent that crashed on Monday remember the fix on Tuesday with nothing but markdown files? In this run, yes: the first session needed 5 requests and crashed once, and the second session, a brand new process, needed 3 requests and never crashed. The memory itself is `memory.py`, 30 lines.

## Run it

From inside this folder:

```
pip install -r requirements.txt
python3 run.py
```

I ran it with Python 3.11 and `anthropic==2.22.0`. No API key is needed. `run.py` starts the agent twice and the limits check once, prints the collected numbers as JSON, and rewrites `results.json`. The raw output of the three runs goes to `run.log`. Use macOS or Linux: the demo command sets a variable inline (`APP_ENV=test python test_shop.py`), and `python` has to resolve inside the shell (`run.py` puts the interpreter you ran it with on the PATH for that).

You can also run the pieces yourself:

```
python3 agent.py "Run the tests"   # answer y at each prompt; saves shop/memory/tests.md
python3 agent.py "Run the tests"   # a new process: finds and reads the note
python3 limits.py                  # no model; works in a temporary folder
```

Delete `shop/memory` to make the agent forget everything and start again.

## What's real and what's scripted

Real: the memory files on disk, the shell commands the agent runs, the crash (`KeyError: 'APP_ENV'` from `shop/config.py`), the harness loop, the safety checks on note names, and the index cutoff.

Scripted: the model. `stub.py` is a local HTTP server that speaks the Messages API format and replays a fixed list of replies. It chooses between two scripts by checking one real thing: whether the first message of the request lists `tests.md` in the memory index. So the request counts (5 and 3) come from the script, not from a model's judgment. Read them as the idea, not a benchmark. A real model decides on its own whether to save or read a note.

## How the code works

In the order they run:

**`run.py`** deletes `shop/memory`, runs `agent.py` twice and `limits.py` once as separate processes, and parses their output with regular expressions into `results.json`. Each agent run is a separate process on purpose: the second one starts with an empty conversation and only the files on disk to go on.

**`memory.py`** is the whole memory, 30 lines. Notes are markdown files in `memory/`, and `memory/MEMORY.md` is an index with one line per note.
- `note(name)` turns a name into a path and raises `ValueError` unless the file sits directly inside the memory folder, ends in `.md`, and isn't the index. That one check blocks `../config.py`.
- `save_memory(name, summary, text)` writes the note, drops any existing index line for the same name, and appends the new line. Saving twice never duplicates.
- `read_memory(name)` returns one note.
- `load_index()` returns the newest 200 index lines, or `(empty)`.

```python
def load_index() -> str:
    newest = index_lines()[-MAX_LINES:]
    return "\n".join(newest) or "(empty)"
```

**`harness.py`** is an agent loop: send the messages, run any tool the model asks for, send the results back, stop when the model stops asking. Memory adds two things. `SPEC` gets two tools, `save_memory` and `read_memory`. And `agent()` pastes `memory.load_index()` in front of the task in the first user message, so each session knows which notes exist before its first request. Running a shell command asks for a `y` first, and a short deny list (`rm `, `sudo `, `git push`, `curl `) is refused outright.

**`stub.py`** is the fake model. `NO_MEMORY` is the five-step script (run, read `config.py`, rerun with the variable, save a note, answer). `WITH_MEMORY` is the three-step script (read the note, run the right command, answer).

**`agent.py`** wires it together: it switches into `shop/`, starts the stub server, points the Anthropic client at it, prints the memory index and each tool call, then prints the answer and the number of requests the stub received.

**`shop/`** is the tiny project the agent tests. `config.py` reads `APP_ENV` at import with no default, so running the tests without it crashes. `test_shop.py` has two tests.

**`limits.py`** needs no model. It tries three bad names (`../config.py`, `../../secrets.md`, `MEMORY.md`), saves `tests.md` twice, then saves 249 more notes. The index then has 250 lines but `load_index()` returns 200, and `tests.md`, the oldest, is no longer in them.

## Results

| What it measures | Value | Unit |
|---|---|---|
| Lines in `memory.py` | 30 | lines |
| Monday: requests, crashes | 5, 1 | requests, crashes |
| Tuesday: requests, crashes | 3, 0 | requests, crashes |
| Index lines after saving `tests.md` twice | 1 | lines |
| Notes saved / loaded into the index | 250 / 200 | notes |
| Notes silently dropped | 50 | notes |
| `tests.md` still loaded after 250 notes | false | |
| Bad note names refused | 3 | names |

`claims.json` maps each number the video states to its field in `results.json`. Rerunning `python3 run.py` rewrites `results.json`, so you can compare it with the saved copy.

## Change it

- Use a real model: in `agent.py`, replace the client line with `anthropic.Anthropic()` (it reads `ANTHROPIC_API_KEY`) and set `ANTHROPIC_MODEL` to a model ID from Anthropic's models page. The counts will differ, and the model may skip the note.
- Change the cutoff: set `MAX_LINES` in `memory.py` to 20 and rerun `limits.py` to see the oldest notes fall out sooner. Editing that file changes its line count.
- Add a case: put a third bad name in the tuple in `limits.py`, for example one with a space or a nested folder.

## Limits

This run does not show that memory makes a real agent faster. The request counts are replayed from a script. It also does not show that the model picks the right notes: the stub always knows which one to read. The tempting wrong conclusion is "memory makes agents need fewer requests". The 5 and 3 only prove the plumbing works: a note written by one process reaches the next. Notes are also trusted as written, so anything that can write a note can steer every later session, and nothing here checks a note against the repo before the agent acts on it.
