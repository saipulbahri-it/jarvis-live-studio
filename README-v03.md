# JARVIS Digital Human v0.3 — M1 Video Studio

**Upgrade v0.2: tiga mode avatar.** Aplikasi Python + browser lokal, bukan native `.app`. Tidak ada model neural/weights yang dibundel. Video HeyGen yang sudah dibuat tersedia di Video avatar milik pengguna (tidak dibundel).(login akun Anda). Video berdurasi sekitar 13 detik; file MP4 tidak dibundel karena transfer dari layanan tidak berhasil. Unduh video tersebut dari akun HeyGen lalu impor di Jarvis. Jangan membagikan ZIP ini karena memuat foto pribadi Anda.

## Mulai cepat

1. Ekstrak ZIP di MacBook M1. Instal Python 3.10+ jika belum ada; jalankan `Start-Jarvis.command` atau `python3 server.py` di Terminal. Buka `http://127.0.0.1:8765` (Chrome disarankan). Tutup v0.2 sebelum menjalankan v0.3.
2. Live studio → Digital human → **Avatar engine**. Pilih salah satu mode di bawah. Foto Anda tersedia sejak awal; model AI dan suara lokal tetap bisa dikonfigurasi seperti versi sebelumnya.
3. Open Broadcast output untuk jendela siaran 9:16. Gunakan window capture OBS / TikTok LIVE Studio jika didukung; browser dan profil yang sama. Output video sengaja muted supaya audio hanya keluar dari panel utama; capture audio panel utama secara terpisah (mis. BlackHole). Jangan gunakan OBS Browser Source terpisah karena BroadcastChannel tidak berbagi profil. Mulai/akhiri LIVE secara manual; uji video/audio dahulu. AI disclosure selalu ditampilkan di output.

## Mode avatar

| Mode | Cara menggunakan | Batasan |
| --- | --- | --- |
| Local photo | Test speaking avatar, gunakan macOS TTS/Ollama sesuai konfigurasi | Animasi mulut 2D berdasarkan amplitudo, bukan wajah neural |
| Recorded MP4 | Download video HeyGen Anda, pilih Import avatar video, lalu Play clip | Putar rekaman sekali; bukan jawaban komentar. Ketika selesai kembali ke foto. Jawaban baru menggunakan TTS lokal biasa. |
| HeyGen cloud clips | Masukkan API key dan voice ID, centang persetujuan cloud, lalu Test speaking avatar atau balas komentar secara manual | Setiap jawaban menghasilkan video baru; memerlukan internet, akses API dan kredit, tidak real-time. Audio mengikuti video, bukan TTS lokal. |

Video impor MP4/WebM maksimum 150 MB disimpan sebagai blob lokal dalam memori browser; impor ulang setelah restart. Gunakan MP4 H.264 + AAC yang kompatibel dengan browser. Video cloud diputar lewat URL bertanda tangan yang diberikan HeyGen; URL ini tidak permanen. Panel broadcast mengikuti pemutaran panel utama dengan koreksi waktu, bukan streaming frame neural real-time. Video source bisa gagal jika codec, autoplay, akses CDN atau browser tidak mendukungnya. Tekan Play/Test lagi jika browser memerlukan interaksi; jangan ulangi job cloud tanpa memeriksa dashboard karena bisa menghabiskan kredit.

## Cloud avatar: konfigurasi dan privasi

- Gunakan API key milik sendiri dari HeyGen (https://developers.heygen.com/). Akses ChatGPT/HeyGen tidak otomatis memberi aplikasi lokal kredensial API. Key hanya di DOM/sesi dan request backend loopback; tidak disimpan ke localStorage, ZIP, atau diteruskan ke LLM. Voice ID bawaan adalah kandidat suara Indonesia yang digunakan untuk demo; ketersediaannya tergantung akun/API. Ganti dengan ID suara HeyGen yang didukung. Adapter mengirim engine `heygen_voice` dan model `heygen-voice-1`.
- **Centang izin cloud hanya jika Anda setuju** foto yang dipilih dan jawaban teks dikirim ke HeyGen dan setiap respons menggunakan kredit sesuai paket API. Foto asli tetap lokal di mode foto dan video impor. Frame kamera tidak dikirim ke HeyGen oleh adapter; frame yang dianalisis dikirim ke provider LLM yang dipilih.
- Adapter menggunakan `POST https://api.heygen.com/v3/videos` dengan foto base64 dan script, kemudian `GET /v3/videos/{id}` setiap 15 detik hingga selesai atau maksimum sekitar 10 menit. Tidak ada retry pembuatan otomatis. Auto voice reply dimatikan saat cloud mode untuk mencegah pemborosan kredit; pilih Reply with voice per komentar. Hasil yang gagal tidak otomatis dialihkan ke TTS, sehingga tidak ada audio ganda. Ganti engine secara manual setelah turn selesai.
- Cancel local playback/wait atau Emergency stop menghentikan pemutaran dan polling lokal. Job cloud yang sudah diterima HeyGen **dapat tetap dirender dan menggunakan kredit**. Periksa dashboard HeyGen jika terjadi error/timeout, jangan langsung mengulang. Tombol stop tidak menghentikan LIVE TikTok.
- Referensi kontrak API: https://github.com/heygen-com/skills-legacy/blob/master/skills/avatar-video/references/video-generation.md. API aktual belum diuji dengan key pengguna.

## Pengujian v0.3

`python3 -m unittest discover -s tests -v` — 14 test backend lulus (5 test baru cloud avatar, termasuk persetujuan, input foto, request payload, status, dan URL). Provider dimock, bukan permintaan berbayar. `node --check static/app.js`, `node --check static/video-avatar.js`, `node --check static/overlay.js` — lulus. Pengujian browser dengan Chromium Playwright terblokir kebijakan lingkungan (ERR_BLOCKED_BY_ADMINISTRATOR); pemutaran aktual, sinkronisasi window, MacBook M1, HeyGen REST, mikrofon, kamera, OBS dan TikTok belum terverifikasi end-to-end. Tidak ada klaim FPS, latensi rendah, atau kualitas neural lokal. Mode cloud adalah video per jawaban, bukan live avatar WebRTC. Model neural lokal dan streaming avatar real-time belum diimplementasikan. Untuk 8 GB gunakan mode ringan model teks dan nonaktifkan vision; untuk 16 GB coba model vision kecil sesuai kinerja perangkat.

## Dokumentasi fitur dasar versi sebelumnya

# JARVIS Digital Human — v0.2 (MacBook M1)

## Mulai cepat (Bahasa Indonesia)

1. Ekstrak ZIP. Instal Python 3.10+ jika belum ada (https://www.python.org/downloads/macos/). Gunakan Chrome versi Mac Apple Silicon. Tidak perlu CUDA, pip atau model avatar tambahan untuk mode foto ringan.
2. Klik `Start-Jarvis.command` atau dari Terminal buka folder hasil ekstrak dan jalankan `python3 server.py`. Buka http://127.0.0.1:8765. Jika launcher tidak dapat dieksekusi, gunakan Terminal; tidak perlu mematikan Gatekeeper.
3. Di Configuration pilih Voice synthesis → macOS local voice (say). Di Terminal jalankan `say -v '?'` untuk daftar nama suara terinstal. Pilih suara bahasa Indonesia jika tersedia (misalnya Damayanti jika terdaftar), masukkan nama tepat pada Voice name. Jika perlu unduh suara dari pengaturan Accessibility macOS. Klik Save settings.
4. Live studio → Test speaking avatar. Tes ini tidak memerlukan LLM atau TikTok. Aset demo non-pribadi tersedia sebagai `static/portrait.webp`; unggah foto milik Anda sendiri melalui UI. Gunakan slider Mouth X/Y/width untuk menyesuaikan. Foto baru hanya disimpan dalam sesi browser; pemuatan foto baru menonaktifkan kedipan kalibrasi bawaan. Avatar berupa deformasi foto 2D, bukan model 3D atau neural human video. Mulut mengikuti amplitudo audio (browser TTS menggunakan animasi perkiraan), bukan fonem/viseme akurat. Kedipan dan gerak bingkai bersifat simulasi. Tidak ada gerakan tangan independen.
5. Untuk percakapan, instal Ollama (https://ollama.com/download/mac). Pada M1 8 GB gunakan model teks kecil seperti `ollama pull gemma3:1b`, isi model ID, nonaktifkan Include camera dan Periodic vision. Untuk vision coba `ollama pull gemma3:4b` terutama jika RAM 16 GB; performa belum diukur. Pilih model, Check connection, Save settings. Perlu ruang RAM untuk browser dan aplikasi siaran juga. Jangan jalankan model besar jika sistem mulai swap berat.
6. Open Broadcast output untuk jendela 9:16 (canvas internal 540×960). Pilih window capture di TikTok LIVE Studio atau OBS jika tersedia. Buka output di browser dan profil yang sama, bukan OBS Browser Source. Pertahankan panel utama terbuka. Avatar dan kamera input berbeda; kamera tidak dikirim ke output ketika mode avatar aktif. Gunakan macOS Screen Recording permission, capture window, dan audio application capture atau BlackHole sesuai dukungan. Tes audio/video sebelum LIVE. Mulai/akhiri LIVE dari TikTok sendiri. Emergency stop hanya menghentikan kontrol lokal dan mengosongkan output avatar, bukan siaran TikTok.

## Komentar LIVE di Mac (opsional)

TikFinity desktop Event API hanya tersedia di Windows menurut dokumentasi TikFinity. Pada Mac ada bridge opsional `chat_bridge.py` memakai pustaka pihak ketiga TikTokLive yang tidak resmi. Gunakan hanya untuk LIVE Anda sendiri, jika diizinkan oleh kebijakan dan akses platform. Dapat gagal karena perubahan layanan, keterbatasan region atau kebutuhan akses eksternal. Tidak ada pengambilan password, cookie, token login, atau bypass. Bridge tidak memulai LIVE dan tidak mengirim komentar ke TikTok. Untuk cara tanpa bridge, pilih Add real comment manually dan salin komentar dari LIVE Studio.

Di Terminal kedua pada folder aplikasi:

```sh
python3 -m venv .venv-chat
source .venv-chat/bin/activate
python -m pip install -r requirements-chat.txt
python chat_bridge.py --demo
```

Klik Connect chat di Jarvis dengan WebSocket default `ws://127.0.0.1:21213/`. Mode demo mengirim komentar berlabel SIMULATION. Untuk mencoba LIVE sendiri, hentikan demo (Ctrl+C), lalu `python chat_bridge.py username_anda` (tanpa spasi); sambungkan ulang bila perlu. TikTokLive dapat menggunakan layanan penandatanganan eksternal; tinjau kebijakan dan lisensinya. Tidak perlu memberi data login. Tunggu status `connected` dari bridge, bukan sekadar `Bridge connected`. Ctrl+C menghentikan konektor, tidak mengakhiri LIVE. Tidak ada reconnect otomatis. Bridge hanya menerima origin browser localhost port 8765. Aktifkan auto-reply hanya setelah uji manual dan dengan pengawasan manusia. Patuhi kebijakan LIVE dan disclosure AI, termasuk larangan khusus TikTok Shop apabila berlaku.

## Pengujian dan batasan v0.2

- Backend diuji pada Linux dengan provider dan macOS say/afconvert dimock. Bukan uji perangkat Mac fisik. JavaScript diperiksa dengan Node. Uji browser Chromium gagal karena URL lokal diblokir oleh lingkungan build. Kamera, audio sungguhan, animasi di browser, konektor LIVE eksternal dan output OBS/TikTok belum diuji end-to-end pada M1.
- Foto asli tidak disertakan di riwayat Git ini. Foto avatar tidak dikirim ke provider AI pada mode lokal; mode cloud v0.3 mengirim foto ke HeyGen sesuai izin. Frame kamera dikirim ke provider yang Anda konfigurasi hanya saat analisis visual. Audio dan komentar dikirim ke provider sesuai pengaturan. Custom foto tinggal di memori browser.
- Belum ada native installer, model neural seperti MuseTalk/LiveTalking, voice cloning bawaan, full-duplex audio/video, analisis video kontinu, akses audio tamu LIVE, atau start LIVE otomatis. Mode avatar ringan dipilih karena RAM M1 belum diketahui. Custom TTS/STT server masih bisa digunakan dari konfigurasi lama.

## Dokumentasi fitur dasar (v0.1, beberapa bagian sudah digantikan oleh catatan v0.2 di atas)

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

`python -m unittest discover -s tests -v` runs backend tests (provider payloads mocked). `node --check static/app.js` checks JS syntax. `node --check static/overlay.js` checks overlay JS. A Chromium end-to-end run was attempted in the build environment but local URLs were blocked by administrator policy, so browser UI/camera/audio were NOT verified end-to-end. Real provider/model inference, real microphone, real TikTok and OBS are not verified. No executable installer, model weights, native Gemini Live, true full-duplex, neural avatar rendering, persistent memory, guest audio, automatic broadcast initiation, or independent content moderation engine is included. The app is a development MVP, not production-ready. API keys are session-only, settings saved in browser localStorage, and history/comments held in browser memory. An external API call can send frames/text/audio to that provider. Do not configure untrusted endpoints.

## Structure

- `server.py`: loopback HTTP server, provider adapter, origin/session-token checks.
- `static/`: live control UI, settings, camera/voice and chat bridge, output overlay.
- `tests/`: standard-library API tests.
- `start-windows.bat`, `start.sh`: launchers.
