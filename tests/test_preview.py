import http.client
import json
import os
import threading
import unittest
from unittest.mock import patch
import server
from codespace_preview import PreviewHandler, preview_host


class TestPreview(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {"CODESPACES": "true", "CODESPACE_NAME": "jarvis-test", "GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN": "app.github.dev"})
        self.env.start()
        self.app = server.ThreadingHTTPServer(("127.0.0.1", 0), PreviewHandler)
        self.thread = threading.Thread(target=self.app.serve_forever, daemon=True)
        self.thread.start()
        self.host = preview_host(self.app.server_port)
        self.origin = "https://" + self.host

    def tearDown(self):
        self.app.shutdown()
        self.app.server_close()
        self.thread.join()
        self.env.stop()

    def call(self, method, path, host=None, origin=None, token=None, body=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.app.server_port, timeout=5)
        headers = {"Host": host or self.host}
        if origin is not None:
            headers["Origin"] = origin
        if token is not None:
            headers["X-Jarvis-Token"] = token
        if body is not None:
            headers["Content-Type"] = "application/json"
            body = json.dumps(body)
        try:
            conn.request(method, path, body, headers)
            r = conn.getresponse()
            return r.status, r.read()
        finally:
            conn.close()

    def test_private_origin(self):
        self.assertEqual(self.call("GET", "/")[0], 200)
        self.assertEqual(self.call("GET", "/", host="evil.app.github.dev")[0], 403)
        self.assertEqual(self.call("GET", "/api/session", origin="https://evil.example")[0], 403)
        self.assertEqual(self.call("GET", "/api/session", origin=self.origin)[0], 200)
        local = f"127.0.0.1:{self.app.server_port}"
        self.assertEqual(self.call("POST", "/api/models", host=local, origin=self.origin, token=server.TOKEN, body={})[0], 200)
        self.assertEqual(self.call("POST", "/api/models", token=server.TOKEN, body={})[0], 403)
        self.assertEqual(self.call("POST", "/api/models", origin=self.origin, body={})[0], 403)

    def test_demo_no_external_providers(self):
        with patch.object(server, "request", side_effect=AssertionError("Provider must not be called")), patch.object(server.LIVE, "start", side_effect=AssertionError("LiveAvatar must not be called")):
            status, body = self.call("POST", "/api/chat", origin=self.origin, token=server.TOKEN, body={"config": {"base": "https://example.com"}, "text": "hello"})
            self.assertEqual(status, 200)
            self.assertIn("DEMO:", json.loads(body)["text"])
            for route in ("live/start", "live/check", "avatar/start", "neural/render", "tts"):
                self.assertEqual(self.call("POST", "/api/" + route, origin=self.origin, token=server.TOKEN, body={})[0], 403)

    def test_invalid_codespace(self):
        with patch.dict(os.environ, {"CODESPACE_NAME": "../evil"}):
            with self.assertRaises(RuntimeError):
                preview_host(8765)


if __name__ == "__main__":
    unittest.main()
