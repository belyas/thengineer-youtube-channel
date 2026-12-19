"""A local stand-in for the Messages API: it replays a scripted model, so the
MCP server, the harness and the tool calls are real but the model's replies are not."""
import json, threading
from http.server import BaseHTTPRequestHandler, HTTPServer

def block(i, name, args):
    return {"type": "tool_use", "id": f"toolu_{i}", "name": name, "input": args}

SCRIPT = [
    ([block(1, "search_notes", {"query": "deploy"})], "tool_use"),
    ([block(2, "read_note", {"name": "deploy-guide.md"})], "tool_use"),
    ([block(3, "read_note", {"name": "deploy.md"})], "tool_use"),
    ([{"type": "text", "text": "Run make test, tag the release, then make release."}],
     "end_turn"),
]
REQUESTS = []

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        REQUESTS.append(body)
        content, stop = SCRIPT[len(REQUESTS) - 1]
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

def start(port: int = 8767):
    server = HTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server
