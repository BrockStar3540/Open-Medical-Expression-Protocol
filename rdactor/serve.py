"""Serve Rdactor and its source on loopback. There is no image upload endpoint."""
import argparse
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
OCR = "ocr-engine/7.0.0/"
FILES = ["index.html", "rdactor-logo.png", "review.css", "open.js", "local-image-review.js", "serve.py", "README.md"]
THIRD_PARTY = ["VENDOR.json", "NOTICE.txt", "eng.traineddata", "local-worker.js",
               "tesseract-core-lstm.wasm.js", "tesseract.min.js", "worker.min.js"]
TYPES = {".png": "image/png", ".html": "text/html", ".js": "text/javascript", ".css": "text/css",
         ".txt": "text/plain", ".json": "application/json", ".py": "text/plain", ".md": "text/plain"}


def assets():
    paths = {"/" + p: ROOT / p for p in FILES + [OCR + n for n in THIRD_PARTY]}
    paths["/license.txt"] = ROOT.parent / "LICENSE"
    paths["/application-exception.txt"] = ROOT.parent / "LICENSES" / "application-exception.txt"
    data = {k: (TYPES.get(Path(k).suffix, "application/octet-stream"), v.read_bytes())
            for k, v in paths.items()}
    for name, expected in json.loads(data["/" + OCR + "VENDOR.json"][1])["runtime_sha256"].items():
        if sha256(data["/" + OCR + name][1]).hexdigest() != expected:
            raise ValueError("Unexpected OCR file " + name)
    buf = BytesIO()
    with ZipFile(buf, "w") as archive:
        for path, (_, body) in data.items():
            archive.writestr(paths[path].relative_to(ROOT.parent).as_posix(), body)
    data["/source.zip"] = "application/zip", buf.getvalue()
    data["/"] = data["/index.html"]
    return data


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get('Host') not in {f'127.0.0.1:{self.server.server_port}', f'localhost:{self.server.server_port}'}:
            self.send_error(400)
            return
        item = self.server.assets.get(self.path)
        if item is None:
            self.send_error(404)
            return
        kind, body = item
        self.send_response(200)
        self.send_header("Content-Type", kind + ("; charset=utf-8" if kind.startswith("text/") else ""))
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; img-src 'self' data:; style-src 'self'; script-src 'self' 'wasm-unsafe-eval'; "
                         "worker-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def serve(port):
    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as server:
        server.assets = assets()
        print(f"Rdactor runs at http://127.0.0.1:{server.server_port}  (Ctrl+C to quit)", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    serve(parser.parse_args().port)
