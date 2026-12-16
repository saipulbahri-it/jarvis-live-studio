"""Chromium end-to-end smoke with synthetic devices and a local fake Ollama."""
import json
import os
import sys
import threading
import unittest
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright, expect

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import server
from codespace_preview import PreviewHandler


class MockOllama(BaseHTTPRequestHandler):
    def respond(self, payload):
        data = json.dumps(payload).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.respond({"models": [{"name": "jarvis-test"}]})

    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        self.respond({"message": {"content": "QA: hello from local mock"}})


class Smoke(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servers = [ThreadingHTTPServer(("127.0.0.1", 0), handler) for handler in (server.Handler, MockOllama, PreviewHandler)]
        for app in cls.servers:
            threading.Thread(target=app.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.servers[0].server_port}"
        cls.model = f"http://127.0.0.1:{cls.servers[1].server_port}"
        cls.preview = f"http://127.0.0.1:{cls.servers[2].server_port}"
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(args=["--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream"])

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()
        for app in cls.servers:
            app.shutdown()
            app.server_close()

    def setUp(self):
        self.context = self.browser.new_context(permissions=["camera", "microphone"], viewport={"width": 1440, "height": 1000})
        self.errors = []
        self.page = self.context.new_page()
        self.page.on("pageerror", lambda e: self.errors.append(str(e)))
        self.page.goto(self.base, wait_until="domcontentloaded")
        expect(self.page.locator("#log")).to_contain_text("Local studio ready")

    def tearDown(self):
        self.context.close()

    def test_studio_and_mock_chat(self):
        p = self.page
        p.locator('[data-page="settings"]').click()
        expect(p.locator("#settings")).to_be_visible()
        p.locator("#base").fill(self.model)
        p.locator("#model").fill("jarvis-test")
        p.locator("#key").fill("QA-NOT-A-REAL-KEY")
        p.locator("#save").click()
        self.assertNotIn("QA-NOT-A-REAL-KEY", p.evaluate("localStorage.getItem('jarvis-config')"))
        p.locator("#checkModel").click()
        expect(p.locator("#checkModel")).to_contain_text("Connected")
        p.locator('[data-page="studio"]').click()
        p.locator("#muteBtn").click()
        p.locator("#prompt").fill("Hello QA")
        p.locator("#send").click()
        expect(p.locator("#transcript")).to_contain_text("QA: hello from local mock")
        expect(p.locator("#runStatus")).to_have_text("STANDBY")
        p.locator("#demoBtn").click()
        expect(p.locator("#pending")).to_have_text("1")
        p.get_by_role("button", name="Skip", exact=True).click()
        expect(p.locator("#pending")).to_have_text("0")
        p.locator("#avatarMode").select_option("live")
        expect(p.locator("#liveControls")).to_be_visible()
        expect(p.locator("#liveSandbox")).to_be_checked()
        expect(p.locator("#liveRegularConsent")).to_be_disabled()
        p.locator("#liveSandbox").uncheck()
        expect(p.locator("#liveRegularConsent")).to_be_enabled()
        p.locator("#avatarMode").select_option("photo")
        p.locator("#stopAll").click()
        expect(p.locator("#runStatus")).to_have_text("STOPPED")
        self.assertEqual(self.errors, [])
        Path("qa-artifacts").mkdir(exist_ok=True)
        p.screenshot(path="qa-artifacts/studio.png", full_page=True)

    def test_camera_and_overlay(self):
        p = self.page
        p.locator("#cameraBtn").click()
        expect(p.locator("#camStatus")).to_have_text("Active", timeout=15000)
        p.wait_for_function("document.getElementById('camera').videoWidth > 0")
        with p.expect_popup() as popup:
            p.locator("#openOverlay").click()
        overlay = popup.value
        expect(overlay.locator("#disclosure")).to_contain_text("AI AVATAR")
        p.locator("#stopAll").click()
        expect(p.locator("#camStatus")).to_have_text("Off")
        expect(p.locator("#runStatus")).to_have_text("STOPPED")
        self.assertEqual(self.errors, [])

    def test_preview(self):
        p = self.page
        p.goto(self.preview, wait_until="domcontentloaded")
        expect(p.locator("#demo-notice")).to_be_visible()
        p.locator("#muteBtn").click()
        p.locator("#prompt").fill("Preview QA")
        p.locator("#send").click()
        expect(p.locator("#transcript")).to_contain_text("DEMO: Halo!")
        self.assertEqual(self.errors, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
