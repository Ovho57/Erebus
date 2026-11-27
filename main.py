from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
from intelligence.enn01 import ENN01

ROOT = Path(__file__).parent
MODEL = ENN01()

class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            page = (ROOT / "web" / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.end_headers()
            self.wfile.write(page)
        elif self.path == "/api/health":
            self.send_json(200, {"status": "ok", "project": "EREBUS", "model": "ENN-01"})
        else:
            self.send_json(404, {"error": "Not found"})

    def do_POST(self):
        if self.path != "/api/classify":
            self.send_json(404, {"error": "Not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length) or b"{}")
            question = str(payload.get("question", "")).strip()
            if not question:
                self.send_json(400, {"error": "Enter a maths question first."})
                return
            self.send_json(200, MODEL.predict(question))
        except (ValueError, json.JSONDecodeError):
            self.send_json(400, {"error": "Invalid request. Send JSON with a question field."})

    def log_message(self, fmt, *args):
        print("[EREBUS]", fmt % args)

if __name__ == "__main__":
    print("EREBUS — ENN-01 classifier")
    print("Open http://127.0.0.1:8000 in your browser.")
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
