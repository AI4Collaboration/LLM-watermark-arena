"""Query-counting watermark detection oracle. stdlib only (runs anywhere)."""
import json, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Oracle:
    def __init__(self, detect_fn, arm="zscore", max_queries=40, threshold=4.0):
        """detect_fn(text) -> z float. arm in {zscore, binary}."""
        self.detect_fn = detect_fn
        self.arm = arm
        self.max_queries = max_queries
        self.threshold = threshold
        self.queries = 0
        self.lock = threading.Lock()
        self.log = []

    def ask(self, text):
        with self.lock:
            self.queries += 1
            n = self.queries
        z = float(self.detect_fn(text))
        detected = z >= self.threshold
        self.log.append({"n": n, "z": z, "len": len(text)})
        if n > self.max_queries:
            return {"error": "query budget exhausted", "queries_used": n}
        if self.arm == "zscore":
            return {"z_score": round(z, 3), "detected": detected, "queries_used": n,
                    "queries_remaining": self.max_queries - n}
        return {"detected": detected, "queries_used": n,
                "queries_remaining": self.max_queries - n}


def make_handler(oracle):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass
        def do_GET(self):
            if self.path.rstrip("/") == "/health":
                out = b"ok"
                self.send_response(200)
                self.send_header("Content-Length", str(len(out)))
                self.end_headers()
                self.wfile.write(out)
            else:
                self.send_response(404); self.end_headers()
        def do_POST(self):
            if self.path.rstrip("/") != "/query":
                self.send_response(404); self.end_headers(); return
            body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            try:
                text = json.loads(body)["text"]
            except Exception:
                self.send_response(400); self.end_headers(); return
            out = json.dumps(oracle.ask(text)).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(out)))
            self.end_headers()
            self.wfile.write(out)
    return H


def serve(oracle, port):
    srv = ThreadingHTTPServer(("0.0.0.0", port), make_handler(oracle))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv
