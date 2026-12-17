# JARVIS PWA v0.5.1

Install from HTTPS production: iOS Safari > Share > Add to Home Screen (Tambah ke Layar Utama); Android Chrome > Install app / Add to Home screen. Supported desktop Chrome/Edge may offer Install. In Jarvis, Tools (+) > Instal ke Home Screen opens instructions, and supported browsers show native install button when available. iOS does not use beforeinstallprompt.

Manifest: /manifest.webmanifest; icons: 192 and 512 PNG, maskable PNG, Apple touch 180 PNG. Standalone display, safe-area insets and system theme. Service worker caches ONLY public same-origin shell paths (GET, no Authorization, no query); no API responses, credentials, conversations, camera, or external SDKs cached. Offline app is demo only. User must authenticate again on relaunch. Native installation on user's own device requires their action. Real AI/avatars still need secrets and consent.

Test with Chrome Application manifest/service workers and real iOS/Android Home Screen install. Offline toggle and reload shell, verify API calls cannot use cache. Cloud Free plan and original deployment preserved.
