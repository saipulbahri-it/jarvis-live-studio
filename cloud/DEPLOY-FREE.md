# Deploy to the separate Free account

The dashboard browser created D1 database `jarvis-cloud-v05-free` on the new Free account; the schema was partially initialized. The original `jarvis-cloud-v05` in the other account is not modified. This alternative REST deployment script is **not executed or end-to-end tested yet**.

## Prerequisites

- Current Free plan, no paid overage, confirmed on the new account.
- Register an available free workers.dev subdomain in the NEW account if not already configured.
- Cloudflare API token scoped **only** to the new account, with Workers Scripts Edit and D1 Edit and sufficient read permissions. Do not put the token in Git or chat.
- Node.js 22+.

From a clone of this repository, run in a private terminal (bash or zsh):

```sh
export CLOUDFLARE_ACCOUNT_ID=e7d4a3d99603fd0c0b8cd85b3a6c9831
read -rs "CLOUDFLARE_API_TOKEN?Cloudflare token: " # zsh; in bash use read -rs -p "Cloudflare token: " CLOUDFLARE_API_TOKEN
export CLOUDFLARE_API_TOKEN
export JARVIS_FREE_PLAN_CONFIRMED=yes
export JARVIS_ACCESS_TOKEN="$(openssl rand -hex 32)"
# Save owner token privately before deployment (e.g. macOS password manager).
printf 'Owner token: %s\n' "$JARVIS_ACCESS_TOKEN"
node cloud/deploy-free.mjs
unset CLOUDFLARE_API_TOKEN JARVIS_ACCESS_TOKEN
```

The script refuses the old account, repairs the partial D1 schema without dropping data, refuses to overwrite an existing Worker, binds AI and DB, creates the owner secret and checks health/status. It makes no billing changes. Real providers remain optional; see cloud/README.md for provider secrets and limitations. It does not guarantee that AI/model/media calls work until separately tested. The confirmation flag is an operator attestation, not an automated billing check. If a deployment partially succeeds, inspect the dashboard before retrying.