"""A local stand-in for the Messages API: it replays scripted model replies, so
the harness, the memory files and the commands are real but the model's choices
are not. Which script it plays depends on one real thing: whether the first
message of the request lists tests.md in the memory index."""
import json, threading
from http.server import BaseHTTPRequestHandler, HTTPServer

def use(i, tool, /, **args):
    return ([{"type": "tool_use", "id": f"toolu_{i}", "name": tool,
              "input": args}], "tool_use")

def text(t):
    return ([{"type": "text", "text": t}], "end_turn")

NO_MEMORY = [
    use(1, "run", cmd="python test_shop.py"),
    use(2, "read_file", path="config.py"),
    use(3, "run", cmd="APP_ENV=test python test_shop.py"),
    use(4, "save_memory", name="tests.md",
        summary="how to run the tests (they need APP_ENV)",
        text="Run: APP_ENV=test python test_shop.py\n"
             "Why: config.py reads APP_ENV at import and has no default."),
    text("Tests pass. They need APP_ENV=test."),
]
WITH_MEMORY = [
    use(5, "read_memory", name="tests.md"),
    use(6, "run", cmd="APP_ENV=test python test_shop.py"),
    text("Tests pass."),
]
REQUESTS = []

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        REQUESTS.append(body)
        known = "- tests.md:" in body["messages"][0]["content"]
        script = WITH_MEMORY if known else NO_MEMORY
        content, stop = script[len(REQUESTS) - 1]
        reply = {"id": f"msg_{len(REQUESTS)}", "type": "message",
                 "role": "assistant", "model": body["model"],
                 "content": content, "stop_reason": stop, "stop_sequence": None,
                 "usage": {"input_tokens": 0, "output_tokens": 0}}
        data = json.dumps(reply).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.end_headers()
        self.wfile.write(data)
    def log_message(self, *args): pass

def start(port: int = 8770):
    server = HTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server
