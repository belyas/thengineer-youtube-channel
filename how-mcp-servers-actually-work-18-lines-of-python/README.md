# How MCP Servers Actually Work (18 Lines of Python)

How much code is an MCP server, and what does an agent need to use one? In this run the server is 18 lines of Python, and an agent with no tool list in its own code found both tools, hit an error, recovered and answered in 4 model requests.

## Run it

From inside this folder:

```
pip install -r requirements.txt
python3 run.py
```

I ran it with Python 3.11, `mcp` 2.3.0 and `anthropic` 2.22.0 (both pinned in `requirements.txt`). No API key and no network. `run.py` runs `list_tools.py`, `agent.py` and `errors.py` one after the other, prints the parsed results and rewrites `results.json`. The raw text of each script goes to `run.log`. You can also run any of the three scripts alone, for example `python3 agent.py "How do we deploy?"`.

## What's real and what's scripted

Real: `server.py`, the MCP client in the SDK, the stdio connection, `tools/list`, `tools/call`, the agent loop in `mcp_harness.py`, the notes the tools read, and the errors.

Scripted: the model. `stub.py` is a local HTTP server that speaks the Messages API format and replays four fixed replies: three tool calls, then a final answer. So the agent's choices (including asking for `deploy-guide.md`, a file that doesn't exist) are written down in advance. The numbers below describe the plumbing, not how a real model behaves.

## How the code works

**`server.py`** is the 18-line MCP server (blank lines included). `MCPServer("notes")` creates it. `@mcp.tool()` turns a plain function into a tool: the function name is the tool name, the docstring is the description, and the type hints become the input schema. `search_notes(query)` returns the file names in `notes/` whose text contains the query. `read_note(name)` returns one note; `Path(name).name` strips any directory part so a caller can't read outside `notes/`. `mcp.run()` serves over stdin and stdout.

**`notes/`** holds three tiny Markdown files the tools search and read.

**`list_tools.py`** connects to `server.py` the way any host would: `stdio_client` starts the process, `ClientSession.initialize()` does the handshake, `list_tools()` sends `tools/list`, then `call_tool("search_notes", {"query": "deploy"})` sends `tools/call`. It prints each tool's name, description, required arguments and types.

**`mcp_harness.py`** is the agent loop. Two functions talk to the server: `mcp_tools` turns the `tools/list` reply into the tool definitions the model API wants, and `execute` forwards a tool call through `tools/call` and returns the text plus the `is_error` flag. `agent` loops: send the messages and tools, and if the model stopped to use a tool, run each call and append the results, until it answers or `max_turns` runs out.

**`stub.py`** is the stand-in for the model API. `SCRIPT` lists the four replies in order, `Handler.do_POST` records each request in `REQUESTS` and returns the next reply.

**`agent.py`** starts the stub, points an `anthropic.AsyncAnthropic` client at it, starts `server.py` over stdio and runs `mcp_harness.agent`. It wraps `execute` to print each call and result. The final lines are the answer, the number of requests the stub received and the tool names the model saw in its first request.

**`errors.py`** calls `read_note` with a name that doesn't exist, first on `server.py`, then on `server_fixed.py`, and prints what the client gets back.

**`server_fixed.py`** differs in `read_note` only:

```python
if not path.exists():
    raise ToolError(f"No note named {name}. Call search_notes first.")
```

A plain exception reaches the model as `Error executing tool read_note` and nothing more. A `ToolError` passes its message through, so the model can see what to try next.

**`run.py`** runs the three scripts as subprocesses, parses their output into `results.json` and sorts the search hits, since the order of `glob` depends on the filesystem.

## Results

| What it measures | Value | Unit |
|---|---|---|
| Lines in `server.py` | 18 | lines |
| Tools returned by `tools/list` | 2 (`search_notes`, `read_note`) | tools |
| Notes found by `search_notes deploy` | 2 (`deploy.md`, `oncall.md`) | notes |
| Tool calls the agent made | 3 (one failed) | calls |
| Requests sent to the model | 4 | requests |
| Error for a plain exception | `Error executing tool read_note` | text |
| Error for a `ToolError` | `Error executing tool read_note: No note named deploy-guide.md. Call search_notes first.` | text |

`claims.json` maps each number the video states to its field in `results.json`. Rerunning `python3 run.py` rewrites `results.json`, so you can compare it with the one in this folder.

## Change it

- Use a real model. In `agent.py`, replace the client with `anthropic.AsyncAnthropic()` (reads `ANTHROPIC_API_KEY`) and set `ANTHROPIC_MODEL` to a model ID. A real model picks its own calls, so the output will differ.
- Add a tool. Write another decorated function in `server.py` and rerun `list_tools.py`. The agent sees it with no change to `mcp_harness.py`. Note that `run.py` counts the lines of `server.py`.
- Change what a failure says. Edit the message in `server_fixed.py` and rerun `errors.py`.
- Use the server from an MCP host: point the host at `python3 server.py` (stdio transport).

## Limits

This run shows the mechanism: how a few lines become a tool list and how a call and an error travel. It doesn't show that a real model would make the same calls, recover the same way or answer correctly. Because the replies are scripted, the 4 requests say nothing about how many a real model would need. Nor is 18 lines a general size for a server: these two tools only read local files. A server that writes data or reaches the network needs input checks, access control and a human who can deny the call.
