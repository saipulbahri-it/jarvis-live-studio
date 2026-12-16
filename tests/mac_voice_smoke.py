"""Real macOS synthesis on hosted ARM64 runner, not just a mocked adapter."""
import base64
import io
import platform
import sys
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import server

assert platform.system() == "Darwin" and platform.machine() == "arm64", platform.platform()
result = server.tts({"config": {"tts": "macos", "rate": 1}, "text": "Hello, Jarvis test."})
raw = base64.b64decode(result["audio"].split(",", 1)[1], validate=True)
with wave.open(io.BytesIO(raw)) as wav:
    assert wav.getnframes() > 0 and wav.getsampwidth() == 2
    print(f"macOS ARM64 say + afconvert: {wav.getnframes()} frames, {wav.getframerate()} Hz")
