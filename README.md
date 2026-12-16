# JARVIS 0.4.1 — LiveAvatar LITE Free/Sandbox update (M1)

[![JARVIS QA](https://github.com/saipulbahri-it/jarvis-live-studio/actions/workflows/qa.yml/badge.svg)](https://github.com/saipulbahri-it/jarvis-live-studio/actions/workflows/qa.yml)

**Pengujian gratis:** [Codespaces private demo dan GitHub Actions](docs/QA.md). Preview cloud hanya simulasi; aplikasi lokal tidak berubah.

## Uji gratis: mulai di sini

Periksa paket, saldo kredit, dan API key di dashboard akun masing-masing. Dashboard tidak memiliki konsol Sandbox LITE. Mode Sandbox API menggunakan Wayne (`dd73ea75-1218-4ef3-92ce-606d5f7fbc0a`), durasi sekitar satu menit dan tidak mengurangi kredit menurut dokumentasi. Mode reguler Free memiliki maksimum dua menit, satu sesi bersamaan, watermark, biaya LITE 1 kredit/menit dari kuota. Jangan membeli atau upgrade untuk tes ini.

1. Tutup Jarvis versi lama. Ekstrak paket ini. Instal Python 3.10+ dan Node.js LTS Apple Silicon jika belum ada.
2. Buka https://app.liveavatar.com/developers → Create new API key. Key harus dibuat sendiri di akun; jangan kirim ke chat atau simpan dalam file.
3. Opsional: klik `Check-LiveAvatar.command` atau `python3 check_liveavatar.py`. Input key tersembunyi. Script memeriksa kredit secara read-only; ketik SANDBOX hanya bila ingin menguji token/start/stop segera. Tes CLI tidak menghubungkan WebRTC atau audio.
4. Jalankan `Setup-LiveAvatar.command` sekali (mengunduh SDK LiveKit), lalu `Start-Jarvis.command`. Jika macOS menolak launcher, gunakan Terminal di folder ini: `bash Setup-LiveAvatar.command`, kemudian `python3 server.py`.
5. Configuration: pilih macOS local voice (say), nama suara dari `say -v '?'` atau biarkan default; Save settings. Tidak perlu menjalankan Ollama untuk tes suara tetap.
6. Live Studio → Avatar engine → LiveAvatar interactive video. Masukkan API key di kolom password (hanya sesi). Klik Check API / credits. Biarkan Sandbox dicentang, izinkan pengiriman audio cloud, klik Connect live avatar.
7. Setelah Connected, klik Test API voice. Pastikan video bergerak, suara terdengar, dan log mencatat `LITE speak_ended received`. Browser mungkin meminta klik untuk autoplay. Klik Disconnect segera setelah tes. Server mencoba stop otomatis setelah 55 detik dari token; UI juga memiliki timer, namun koneksi jaringan atau provider dapat menyebabkan stop gagal. Jika gagal, periksa dashboard. Timer UI bersifat estimasi.
8. Untuk uji dengan Daniel, setelah Sandbox berhasil: matikan Sandbox dan centang izin kredit reguler. ID bawaan berasal dari URL preset dashboard sebelumnya, `cef6194c-b58d-41dc-8410-c39e344b0313`, belum divalidasi sebagai API avatar_id; jika ditolak, gunakan ID resmi yang terdaftar di akun. Sesi reguler menggunakan kuota gratis dan server mencoba stop pada 105 detik. Tidak ada pembelian otomatis. Jangan ulangi otomatis jika gagal.
9. Untuk uji jawaban model, jalankan Ollama, pilih model, dan kirim pesan. Setelah jawaban, audio TTS dikirim ke avatar. Untuk komentar gunakan Test comment dan balas manual. Output OBS hanya relay video; audio dari control tab. Lihat bagian lama di bawah.

## Hasil QA update

- 26 tes Python lulus (HTTP/provider simulasi, kredit read-only, kontrak token/start/stop, izin reguler, timer, model lama).
- `node tests/test_lite_protocol.cjs` lulus (mock PCM chunk, speak_end dan interrupt), semua JS lolos pemeriksaan sintaks.
- Browser smoke: ERR_BLOCKED_BY_ADMINISTRATOR pada localhost; tidak diuji end-to-end. API LiveAvatar nyata belum dipanggil dengan key; belum ada key di akun. Tidak ada kredit LiveAvatar yang terpakai dari tes kode. Tidak ada paket dibeli.
- Untuk tes ulang: `python3 -m unittest discover -s tests -v` dan `node tests/test_lite_protocol.cjs`.
- Foto pribadi tidak disertakan; foto tidak dikirim saat Sandbox. SDK tidak dibundel, model lokal dan MP4 tidak dibundel. Ini bukan aplikasi native dan belum tervalidasi pada M1.

## Dokumentasi dasar v0.4 (sebagian instruksi LiveAvatar digantikan oleh panduan di atas)


Ini adalah source code **release kandidat**, Python + browser lokal. Bukan aplikasi native .app, bukan paket model AI, dan belum tervalidasi pada perangkat MacBook M1. Folder static menggunakan aset demo non-pribadi. Dokumentasi v0.3 ada di README-v03.md untuk opsi lama.

## Mulai dalam mode lokal

1. Ekstrak ZIP. Instal Python 3.10+ dari https://www.python.org/downloads/macos/ jika perlu.
2. Tutup Jarvis lama; buka `Start-Jarvis.command` atau jalankan `python3 server.py` di Terminal dari folder ini. Buka `http://127.0.0.1:8765` di Chrome.
3. Di Configuration, klik profil M1 8 GB (model teks, tanpa vision) atau M1 16 GB (model vision); sesuaikan jika memori lebih rendah. Install Ollama dari https://ollama.com/download/mac dan `ollama pull gemma3:1b` atau `ollama pull gemma3:4b` sesuai profil. Klik Check connection / list models. Pilih macOS local voice (say), gunakan `say -v '?'` untuk mencari nama suara lokal; pilih nama yang benar, lalu Save settings.
4. Live studio → Test speaking avatar; gunakan prompt teks atau mic. Browser STT dapat memakai layanan eksternal; untuk offline instal whisper.cpp server sesuai README-v03.md. VAD sederhana pada STT non-browser mengakhiri rekaman setelah ~0.85 s hening setelah suara; maksimum 12 detik (5 detik hands-free). Ini bukan full-duplex dan bukan model VAD neural.
5. Tambahkan komentar demo atau manual untuk menguji jawaban. Gunakan kamera dan Analyze frame / Periodic vision hanya dengan model vision. Ini analisis frame berkala, bukan Gemini Live native.

## Lima engine avatar

| Mode | Input | Output | Syarat |
| --- | --- | --- | --- |
| Local photo | Foto + audio | Animasi 2D | Python, TTS |
| Recorded MP4 | Video impor | Rekaman | MP4/WebM |
| HeyGen cloud clips | Foto + teks | Video per jawaban | HeyGen API key, voice ID, kredit |
| MuseTalk local neural | Video + WAV | Lip-sync neural per jawaban | Server MuseTalk Mac terpisah |
| LiveAvatar interactive | PCM audio | Video berkelanjutan melalui WebRTC | LiveAvatar LITE, SDK, avatar ID, internet |

### Video pribadi yang sudah dibuat

Video avatar milik pengguna (tidak dibundel). Unduh dari akun Anda lalu pilih Recorded MP4 → Import avatar video → Play clip. MP4 asli tidak dibundel. Video impor sekarang disimpan di IndexedDB browser (batas 150 MB, bergantung kuota browser) dan dapat dihapus via Forget saved clip; jangan memakai profil browser bersama. Gunakan MP4 H.264/AAC. Jika penyimpanan browser ditolak, video tersedia hanya dalam sesi.

### MuseTalk lokal (eksperimental, bukan real-time)

Repositori pihak ketiga port MPS: https://github.com/barnent1/musetalk-mac. Tinjau lisensi dan kode; tidak diinstal otomatis. README repo menyebut macOS 14+, Python 3.11, ffmpeg, ~4 GB weights, dan benchmark M3 Ultra lebih lambat dari realtime. M1 dapat lebih lambat, terutama RAM 8 GB. Jangan aktifkan cloud TTS atau layanan publik jika menginginkan lokal penuh.

- Ikuti quickstart repo untuk dependencies dan weights. Jalankan server pada loopback **127.0.0.1:8000**; ubah binding script yang default 0.0.0.0 agar tidak terekspos jaringan. Jangan buka tunnel publik.
- Jarvis → MuseTalk → Check local server. Import video MP4 avatar maksimum 6 MB (bila perlu kompres dengan ffmpeg, contohnya `ffmpeg -i input.mp4 -vf scale=-2:720 -c:v libx264 -crf 26 -an avatar.mp4`). Pilih TTS WAV (macOS say/Piper/compatible). Maks 3 MB WAV, maks 8 MB MP4 hasil. Adapter POST `/` dengan video_b64, audio_b64, avatar_key; hanya menerima endpoint localhost. Timeout provider 90 detik. Jika komputasi lebih lama, hasil belum tersedia dan model eksternal mungkin tetap berjalan.
- Test speaking avatar. Hasil video disuarakan satu kali; tidak ada audio TTS ganda. Video impor berfungsi sebagai sumber visual, bukan referensi suara. Tidak ada weights MuseTalk/LivePortrait dalam ZIP; tidak ada benchmark M1. Koneksi sebenarnya belum diuji.

### LiveAvatar LITE (mode streaming cloud)

Referensi resmi: https://docs.liveavatar.com/ dan https://github.com/heygen-com/liveavatar-starter-livekit-agent-python/blob/master/.agents/skills/liveavatar-integrate/references/lite-mode-guide.md.

1. Instal Node.js LTS Apple Silicon dari https://nodejs.org/ jika belum ada; jalankan `Setup-LiveAvatar.command`. Script mengambil paket livekit-client v2 melalui npm dan menyalin UMD lokal. Tidak ada script JS CDN yang dimuat langsung pada dashboard. Jika versi npm terbaru berubah struktur, periksa dist paketnya.
2. Buat akun/API key LiveAvatar di https://app.liveavatar.com/; ini terpisah dari key/credits video HeyGen. Untuk wajah Anda, buat custom avatar sesuai syarat rekaman video dan persetujuan identitas layanan, lalu salin **LiveAvatar avatar ID**. ID video demo HeyGen tidak dapat digunakan sebagai avatar ID. Sandbox memakai avatar stok, bukan wajah Anda; batas dan biaya mengikuti penyedia.
3. Di Jarvis pilih LiveAvatar interactive video. Masukkan API key (sesi saja), avatar ID; matikan Sandbox bila memakai avatar sendiri. Centang consent hanya jika mengizinkan pengiriman audio TTS ke cloud dan biaya sesi. Connect live avatar. Mode ini memakai Ollama dan TTS lokal yang telah dipilih, bukan LLM bawaan LiveAvatar. Browser speech synthesis tidak menghasilkan file audio sehingga tidak kompatibel.
4. Setelah Connected, Test speaking avatar. Perintah LITE menunggu WebSocket connected, mengubah audio ke PCM 16-bit mono 24 kHz, mengirim potongan audio dan speak_end; video dan suara hasil datang dari room LiveKit. Bukan pipeline audio/LLM full-duplex: LLM dan TTS masih menghasilkan jawaban per giliran. WebRTC menampilkan avatar idle jika layanan mendukungnya. Uji akses WebSocket dari browser dan autoplay; bila koneksi gagal periksa dashboard dan jangan otomatis mengulang job. Sinkronisasi `agent.speak_ended` dan latensi belum teruji dengan akun nyata.
5. Open Broadcast output: relay video WebRTC satu komputer melalui BroadcastChannel, satu jendela output dengan origin/profil browser sama. Output dimute, audio berasal dari panel utama. Relay aktual belum diuji. Jika tidak tampil, capture area video panel utama dengan OBS (hindari menampilkan key/setting). Jangan broadcast sandbox seolah-olah wajah sendiri.
6. Interrupt turn memutus giliran lokal dan mengirim agent.interrupt; Disconnect atau Emergency stop mencoba DELETE sesi provider. API stop dapat gagal (jaringan); buka dashboard LiveAvatar untuk memastikan sesi benar-benar berhenti dan kredit tidak terus terpakai. Jangan meninggalkan sesi terkoneksi. Stop lokal tidak mengakhiri siaran TikTok. Auto-reply cloud dinonaktifkan; pilih komentar manual untuk menjaga biaya.

## TikTok LIVE di Mac

Gunakan akun yang memenuhi syarat LIVE, OBS window capture dan routing audio yang sesuai Mac (BlackHole atau application audio capture jika tersedia). TikTok LIVE Studio atau stream key hanya jika tersedia pada akun/platform Anda; Jarvis tidak membuka atau mengendalikan broadcast secara langsung. Lihat README-v03.md untuk bridge komentar pihak ketiga (opsional) dan uji `chat_bridge.py --demo`. Selalu beri label avatar AI, cek aturan setempat/TikTok Shop LIVE, dan supervisi manusia. Jangan tampilkan rekaman seolah-olah siaran interaktif sungguhan. Audio penonton sebagai guest belum didukung.

## Pengujian dan batasan

`python3 -m unittest discover -s tests -v`: 21 tes backend lulus termasuk lifecycle/cleanup LiveAvatar, consent, sandbox, validasi data lip-sync, dan HTTP loopback. Semua provider dimock. `node --check static/*.js` (per file) lulus. Browser smoke test terblokir ERR_BLOCKED_BY_ADMINISTRATOR pada URL lokal; UI/media/WebRTC belum diuji end-to-end. Tidak ada biaya cloud dalam test; API key pengguna belum tersedia. SDK npm belum diunduh dalam paket. Belum ada native installer, voice cloning engine internal, model neural bawaan, audio guest, continuous vision Gemini Live atau full-duplex. Seluruh perangkat, akun, provider, kualitas video, FPS dan latensi memerlukan uji di Mac Anda. Konfigurasi model dan suara pihak ketiga tetap pilihan operator. Jangan menyimpan kredensial dalam file.
