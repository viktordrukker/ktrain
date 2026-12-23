"""A static server that can send a part of a file, as the real one does: without it a film cannot be rewound.  serve.py <port> <dir>"""
import http.server, os, re, sys

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        m = re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range", "")); f = self.translate_path(self.path)
        if not m or not os.path.isfile(f): return super().do_GET()
        size = os.path.getsize(f); a = int(m[1]); b = min(int(m[2] or size - 1), size - 1)
        self.send_response(206); self.send_header("Content-Type", self.guess_type(f)); self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Range", f"bytes {a}-{b}/{size}"); self.send_header("Content-Length", str(b - a + 1)); self.end_headers()
        with open(f, "rb") as h:
            h.seek(a)
            try: self.wfile.write(h.read(b - a + 1))
            except (BrokenPipeError, ConnectionResetError): pass

http.server.ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), lambda *a: H(*a, directory=sys.argv[2])).serve_forever()
