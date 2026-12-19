"""A local stand-in for the Messages API: it replays scripted model replies, so
the harness, the subagent loops and the file reads are real but the model's
decisions are not. Each conversation is matched by its first user message."""
import json, threading
from http.server import BaseHTTPRequestHandler, HTTPServer

TASK = "Why does test_total_with_discount fail?"
SUB_CODE = ("Read invoice.py and tax.py. In two sentences, explain how "
            "Invoice.total is computed.")
SUB_TESTS = "Read test_invoice.py. List each test and what it checks."
ANSWER = ("total subtracts the discount twice, but tax is already computed on "
          "the discounted amount. Use subtotal - discount + tax.")

def use(i, name, args):
    return {"type": "tool_use", "id": f"toolu_{i}", "name": name, "input": args}

def text(t):
    return [{"type": "text", "text": t}]

SCRIPTS = {
    "subagents": [
        ([use(1, "delegate", {"task": SUB_CODE}),
          use(2, "delegate", {"task": SUB_TESTS})], "tool_use"),
        (text(ANSWER), "end_turn")],
    "solo": [
        ([use(3, "read_file", {"path": "invoice.py"}),
          use(4, "read_file", {"path": "tax.py"}),
          use(5, "read_file", {"path": "test_invoice.py"})], "tool_use"),
        (text(ANSWER), "end_turn")],
    SUB_CODE: [
        ([use(6, "read_file", {"path": "invoice.py"}),
          use(7, "read_file", {"path": "tax.py"})], "tool_use"),
        (text("total = subtotal - discount - discount + tax. tax_for() is "
              "applied to subtotal - discount, so the discount counts twice."),
         "end_turn")],
    SUB_TESTS: [
        ([use(8, "read_file", {"path": "test_invoice.py"})], "tool_use"),
        (text("3 tests: subtotal, tax with no discount (DE), and total with "
              "a 10% discount, which expects 108.00."), "end_turn")],
}
MODE = {"parent": "subagents"}
REQUESTS = []  # (conversation, body)

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        first = body["messages"][0]["content"]
        key = MODE["parent"] if first == TASK else first
        turn = sum(1 for k, _ in REQUESTS if k == key)
        REQUESTS.append((key, body))
        content, stop = SCRIPTS[key][turn]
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

def start(port: int = 8768):
    server = HTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server
