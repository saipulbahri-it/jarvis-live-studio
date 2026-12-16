# JARVIS 0.5 Cloud & Hybrid RC1

Cloud worker is a separate application. Local v0.4.1 stays intact: python3 server.py.
Deployed target: https://jarvis-cloud-v05.saipulbahri-it.workers.dev/
Public UI/demo uses no D1/AI/provider calls. All /api routes require same-origin POST and a strong owner bearer secret. Never enter credentials in demo or commit them. Owner token is held in page memory only.

## Unlock real services (Free plan only)
In Cloudflare Dashboard > Workers & Pages > jarvis-cloud-v05 > Settings > Variables and Secrets:
- Add **Secret** JARVIS_ACCESS_TOKEN: generate at least 32 random characters (e.g. openssl rand -hex 32). Do not share it in chat.
- Verify account Workers Free and remaining account-wide AI/D1 quotas in Billing. Set **text variable** FREE_PLAN_CONFIRMED=yes only after confirming Free and no paid overage. If changed, remove flag.
- Optional **Secret** LIVEAVATAR_API_KEY. Only sandbox Wayne is permitted; 3 attempts per UTC day, 50-second browser deadline and provider sandbox limit. No regular paid session.
- Optional **Secret** SIMLI_API_KEY, text SIMLI_FACE_ID from your own free account; confirm free-only and no overage in Simli dashboard, then text SIMLI_FREE_CONFIRMED=yes. Max 1 attempt/day and 10/month, provider max 60s, idle 25s. These app limits count attempts, not real billing balances.
- No subscription is created by this source. Other account usage shares free quotas. Limits are conservative, not a universal cost guarantee. Failures consume an app attempt; no retry.
- Open site, choose Cloud or Hybrid and Unlock. Demo works without token. Cloud API key stays in Worker secrets; browser receives only short-lived avatar session credentials. SDK modules are pinned external ESM imports, loaded only with explicit consent; for production, vendor audited SDKs and restrict CSP/connect hosts. No owner token in localStorage.
- Browser TTS uses Indonesian language hint, OS/browser voice availability varies. English MeloTTS test and user-selected audio are supported for avatar audio; Indonesian cloud TTS/voice cloning and automatic avatar speech from AI reply are not implemented. Use local custom TTS to generate a file or browser voice when no avatar active.
- Camera snapshot and Whisper recording are opt-in; no continuous multimodal full-duplex. D1 stores only explicitly saved notes and quota counters, not raw media/chat. One owner, no multi-tenant users. Clear notes via UI.
- Real sessions and model calls require live tests after credentials setup. Stop manually; browser pagehide cleanup is best-effort, confirm provider dashboard. No unattended broadcast. TikTok/OBS bridge remains local.
- Deployment uses Cloudflare REST module upload; source modules cloud/worker.mjs, cloud/ui.mjs, schema cloud/schema.sql, binding DB = jarvis-cloud-v05, AI = Workers AI. Do not reset or overwrite existing unrelated Cloudflare resources. API billing read scope was unavailable when created; no paid plan purchased.

## Optional Gemini AI Brain (text and one camera snapshot)
- Google AI Studio: https://aistudio.google.com/api-keys. Use a dedicated eligible Free Tier project with no billing enabled. Model: gemini-3.5-flash-lite. Confirm availability in that project; don't upgrade if free access is denied.
- In Cloudflare Worker secrets set GEMINI_API_KEY (never in Git) and only after checking the project Free tier set GEMINI_FREE_CONFIRMED=yes. FREE_PLAN_CONFIRMED=yes is still required for the Cloudflare account. Select Google Gemini in AI Brain, and explicitly consent to sending data. Maximum 5 Gemini attempts per UTC day within the existing shared 10 chat attempts/day. No paid fallback, grounding tools or automatic retry. Google free-tier content may be used to improve products: do not send personal media or confidential notes. This is snapshot vision, not Gemini Live API full-duplex streaming.
- Local v0.4.1 already supports OpenAI-compatible endpoints: Settings > Provider OpenAI compatible, Base https://generativelanguage.googleapis.com/v1beta/openai, Model gemini-3.5-flash-lite, key from AI Studio (session-only); verify eligible Free Tier and keep camera off for private content. The local compatibility path is not subject to the cloud D1 quota.
- For the separate Free account REST deploy, optional environment variables GEMINI_API_KEY and GEMINI_FREE_CONFIRMED=yes are recognized; never commit them.
- Actual inference still needs a configured key and live test.
