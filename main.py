import os
from http.client import HTTPException
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit
from urllib.request import urlopen


class HelloHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/live":
            body = b"ok"
        elif path == "/hola":
            base_url = os.environ.get("CHAO_URL", "").rstrip("/")
            if not base_url:
                self.send_error(503, "Falta configurar CHAO_URL")
                return
            try:
                with urlopen(f"{base_url}/chao", timeout=3) as response:
                    body = response.read()
            except (OSError, HTTPException, ValueError):
                self.send_error(502, "No se pudo consultar ms-chao")
                return
        else:
            body = b"Hola mundo"

        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    with HTTPServer(("0.0.0.0", port), HelloHandler) as server:
        server.serve_forever()
