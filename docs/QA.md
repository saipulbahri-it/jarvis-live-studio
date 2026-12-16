# Free QA / Codespaces

The existing local application remains unchanged. The cloud preview is deliberately simulated: no Ollama inference, real STT/TTS, LiveAvatar, HeyGen, MuseTalk or external provider calls. Do not enter credentials or personal media into preview. Browser voice may use an external browser service; use Mute voice for deterministic offline UI tests. Keep real provider use on the local Mac.

## Codespaces

1. Open https://github.com/saipulbahri-it/jarvis-live-studio and choose Code > Codespaces > Create codespace (smallest available 2-core machine). Check remaining included quota and set spending limit to zero before starting; do not enable paid overage.
2. In the terminal run `python3 codespace_preview.py` (or Tasks: Run Task > JARVIS: Private demo). The server stays on 127.0.0.1:8765; only port 8765 is configured for forwarding.
3. In Ports confirm 8765 has Visibility **Private** (GitHub default). If it is not private, set it to Private BEFORE opening. For an authenticated gh CLI with Codespaces access: `gh codespace ports visibility 8765:private -c "$CODESPACE_NAME"`. The devcontainer schema does not enforce visibility; do not change it to Public. Never expose the original server.py through a public tunnel.
4. Open the forwarded port. Check the PRIVATE DEMO notice, send a test prompt, test camera, audience queue and overlay. The expected AI response begins DEMO. Linux cannot run macOS say; use browser voice or mute. Microphone/camera permission depends on the actual browser.
5. Stop the preview (Ctrl+C), then stop the Codespace when done. Delete unused Codespaces to avoid persistent storage usage.

## Automated CI

Push and pull_request trigger the workflow; workflow_dispatch allows manual runs. Standard ubuntu-24.04 and macos-15 ARM64 runners, public repositories only, no paid runners. Python 3.10/3.12, Node 22, unit tests, JS syntax/protocol, Chromium Playwright smoke (synthetic camera, mock local model, credentials not saved, audience, overlay, emergency stop, preview). ARM64 also exercises real say/afconvert. No external AI API keys required. Browser/mic hardware, real WebRTC, TikTok and neural inference are not certified. On all jobs success, package a source ZIP as a short-lived Actions artifact (not a public deployment/release).

Run locally:
```sh
python3 -m unittest discover -s tests -v
find static -name '*.js' -exec node --check {} \;
node tests/test_lite_protocol.cjs
python3 -m pip install -r requirements-dev.txt
python3 -m playwright install chromium
python3 tests/ui_smoke.py
# macOS arm64 only:
python3 tests/mac_voice_smoke.py
```
