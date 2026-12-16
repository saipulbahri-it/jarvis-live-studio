"""Private, deterministic UI preview. Never calls any external AI/media API."""
import argparse
import json
import os
import re
from urllib.parse import urlsplit
import server


def preview_host(port):
    if os.environ.get("CODESPACES") != "true":
        return None
    name = os.environ.get("CODESPACE_NAME", "")
    domain = os.environ.get("GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN", "app.github.dev")
    if not re.fullmatch(r"[a-z0-9-]{1,120}", name) or domain != "app.github.dev":
        raise RuntimeError("Unrecognized Codespaces hostname; refusing preview.")
    return f"{name}-{port}.{domain}"


class PreviewHandler(server.Handler):
    def allowed(self):
        host = self.headers.get("Host", "")
        origin = self.headers.get("Origin")
        port = self.server.server_port
        remote = preview_host(port)
        local = {f"localhost:{port}", f"127.0.0.1:{port}"}
        if host == remote and remote:
            return origin == "https://" + remote or (origin is None and self.command == "GET")
        if host not in local:
            return False
        # The authenticated port proxy may rewrite Host to loopback.
        return origin is None or origin == "http://" + host or (
            remote is not None and origin == "https://" + remote
        )

    def do_GET(self):
        if not self.allowed():
            return self.send(403, {"error": "Origin ditolak"})
        if urlsplit(self.path).path == "/":
            html = (server.ROOT / "index.html").read_text(encoding="utf-8")
            html = html.replace("LOCAL CONTROL", "PRIVATE DEMO · SIMULATED AI", 1)
            html = html.replace("</header>", "</header><aside id='demo-notice' style='padding:12px;background:#183c43;color:white'>Preview simulasi: jangan masukkan API key atau data pribadi. Provider eksternal dinonaktifkan. Gunakan browser voice jika tersedia.</aside>", 1)
            return self.send(200, html.encode(), "text/html; charset=utf-8")
        return super().do_GET()

    def do_POST(self):
        if not self.allowed() or self.headers.get("X-Jarvis-Token") != server.TOKEN:
            return self.send(403, {"error": "Origin/token ditolak"})
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if not 0 < n <= server.MAX:
                return self.send(413, {"error": "Ukuran request tidak valid"})
            data = json.loads(self.rfile.read(n))
            if not isinstance(data, dict):
                raise ValueError("Object required")
        except (ValueError, TypeError):
            return self.send(400, {"error": "Invalid JSON"})
        route = urlsplit(self.path).path
        if route == "/api/models":
            return self.send(200, {"models": ["jarvis-demo"]})
        if route == "/api/chat":
            msg = "DEMO: frame received (no visual inference)." if data.get("image") else "DEMO: Halo! Ini respons simulasi JARVIS."
            return self.send(200, {"text": msg})
        if route == "/api/stt":
            return self.send(200, {"text": "DEMO: suara simulasi"})
        if route == "/api/live/stop":
            return self.send(200, {"stopped": True})
        return self.send(403, {"error": "Private demo: external providers and audio rendering disabled."})


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=8765)
    args = p.parse_args()
    preview_host(args.port)
    with server.ThreadingHTTPServer(("127.0.0.1", args.port), PreviewHandler) as app:
        print(f"Private simulated preview: http://127.0.0.1:{args.port}", flush=True)
        print("Codespaces: confirm Ports visibility is Private before opening.", flush=True)
        try:
            app.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
