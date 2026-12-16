# JARVIS Live Studio — v0.1.0

Local-first desktop companion (Python local server + browser UI), not a packaged native executable. Windows, macOS and Linux are intended targets; actual platform compatibility must be tested. No subscription is required by Jarvis itself. AI engines and TikTok/OBS are separate installations.

## Run

1. Install Python 3.10+ and Chrome/Edge. Extract this ZIP.
2. Windows: double-click `start-windows.bat` or run `py -3 server.py`. macOS/Linux: `python3 server.py` (or `sh start.sh`).
3. Open http://127.0.0.1:8765 if the browser does not open. The server binds only to loopback. Do not expose this port to the internet. Keep the terminal open.
4. Open Configuration, configure a provider, click Check connection, select a compatible model, and Save settings. Use Test voice. Return to Live studio.

## AI and vision

- Install Ollama from https://ollama.com. Example: `ollama pull gemma3:4b` and start Ollama if it is not running. Default base `http://127.0.0.1:11434`, model `gemma3:4b`. A vision-capable model is necessary to analyze images. For a smaller text-only model, uncheck Include camera and do not enable Periodic vision.
- Alternative: choose OpenAI-compatible, set base including `/v1` when required, model ID, and optional API key. LM Studio and other compatible servers may work; their specific model/vision capabilities vary.
- Start camera, Analyze frame, or enable Periodic vision. A JPEG frame (maximum width 640 px) is sampled and sent to the configured provider; model observations appear separately and do not speak automatically. A voice or typed question can include the latest frame. This is snapshot-based, not native Gemini Live continuous video or full-duplex audio.
- Camera preview is live; separate output overlay mirrors snapshots at approximately 3 fps. For fluid real camera broadcast add a real camera source in OBS or LIVE Studio, subject to camera device sharing support. No image is saved on disk by the app. Cloud providers may retain/process input per their policies.

## Voice

- Default browser speech recognition can use a cloud service. System voices may also use remote services; select a voice marked local if available. Browser recognition varies by browser and language. Use Test voice to check before broadcasting.
- Fully local STT: install/build whisper.cpp from https://github.com/ggml-org/whisper.cpp. Start `whisper-server --host 127.0.0.1 --port 8080 -m /path/to/ggml-base.bin` using a multilingual model. Choose Whisper.cpp in Jarvis, language `id-ID`, endpoint `http://127.0.0.1:8080`. The microphone is captured as mono 16 kHz PCM WAV and sent per turn. Click again to finish, or wait 12 seconds. Hands-free mode repeats five-second captures after responses; use headphones to avoid feedback. No VAD/full-duplex/barge-in in v0.1.
- Fully local TTS: install `python -m pip install "piper-tts[http]"` in a separate virtual environment. Download a licensed suitable voice following https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/API_HTTP.md. Run `python -m piper_tts.http_server --host 127.0.0.1 --port 5000 -m /path/to/voice.onnx` (CLI may differ by version; inspect `--help`). Choose Piper HTTP, `http://127.0.0.1:5000`; leave voice ID empty for the server default or enter a supported voice ID. Voice quality/language depends on your model. Check voice model license for commercial use.
- OpenAI-compatible STT/TTS options accept a `/v1` base, model IDs, voice ID and optional key. Compatibility is not universal. No voice cloning engine is bundled; use a separately installed, compatible server and a voice you have permission to use.
- The audio plays from the browser. Use Mute voice to stop audio; Emergency stop disables the local mic, camera, chat bridge and auto-reply, and discards pending results. It does NOT end a broadcast in TikTok Studio or cancel computation already received by an external provider. If the browser blocks autoplay, interact with the page and test the voice again.

## TikTok LIVE workflow (account eligibility required)

1. Open TikTok LIVE Studio on a supported device/account. Use https://www.tiktok.com/studio/download or official in-app guidance. No stream key or login data is requested by Jarvis.
2. Install/open TikFinity from https://tikfinity.zerody.one/ and connect your own authorized LIVE. Its Event API bridge is `ws://localhost:21213/`. Choose Connect chat in Jarvis. The status means bridge connected, not proof the TikTok stream is online. The bridge is third-party, not an official TikTok developer comments API; availability/platform compatibility/terms may change. Test comment works without TikTok and is explicitly marked SIMULATION.
3. Manual reply is default: select Reply with voice on a comment. Enable Auto voice reply only with appropriate permission, AI disclosure and human supervision. Disable Hands-free mic loop if auto audience response is desired. There is a bounded 60-comment queue, deduplication when message ID is available, and a configurable cooldown for auto replies. Never rely on AI-only moderation.
4. Open Output OBS. It opens a separate capture-friendly window with AI disclosure, subtitles and sampled camera output. In OBS or TikTok LIVE Studio capture that window (not the entire control panel). Use direct camera capture for smoother footage. OBS virtual camera is video-only. Route Jarvis audio separately using application audio capture if supported, or an OS virtual audio device such as BlackHole (macOS) / VB-CABLE (Windows), and add that input to the streaming software. Verify audio meters and avoid echo before going live. Browser window capture/virtual-camera availability is device-dependent. OBS Browser Source is not supported for the BroadcastChannel overlay because it has a separate browser context; use Window Capture instead.
5. Start/end LIVE manually in TikTok LIVE Studio. Emergency stop is a local control only. Do not use Jarvis to circumvent platform eligibility or automate prohibited broadcasting. TikTok Shop LIVE has special rules against AI-generated voice in certain contexts (see https://seller-us.tiktok.com/university/course?content_id=4581457528243969&learning_id=4357891188557610); do not use this for prohibited Shop LIVE. Check the applicable local policies before broadcasting, disclose AI and obtain consent from people filmed. The app does not ingest audience guest audio; it replies to text comments aloud and listens to the operator's mic.

## Tests and known limits

`python -m unittest discover -s tests -v` runs backend tests (provider payloads mocked). `node --check static/app.js` checks JS syntax. `node --check static/overlay.js` checks overlay JS. A Chromium end-to-end run was attempted in the build environment but local URLs were blocked by administrator policy, so browser UI/camera/audio were NOT verified end-to-end. Real provider/model inference, real microphone, real TikTok and OBS are not verified. No executable installer, model weights, native Gemini Live, true full-duplex, avatar rendering, persistent memory, guest audio, automatic broadcast initiation, or independent content moderation engine is included. The app is a development MVP, not production-ready. API keys are session-only, settings saved in browser localStorage, and history/comments held in browser memory. An external API call can send frames/text/audio to that provider. Do not configure untrusted endpoints.

## Structure

- `server.py`: loopback HTTP server, provider adapter, origin/session-token checks.
- `static/`: live control UI, settings, camera/voice and chat bridge, output overlay.
- `tests/`: standard-library API tests.
- `start-windows.bat`, `start.sh`: launchers.
