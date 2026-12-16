#!/bin/bash
set -e
cd "$(dirname "$0")"
command -v npm >/dev/null || { echo 'Install Node.js LTS (Apple Silicon) from https://nodejs.org/ first.'; exit 1; }
mkdir -p static/vendor
npm install --prefix .livekit-deps --no-audit --no-fund --ignore-scripts livekit-client@2
cp .livekit-deps/node_modules/livekit-client/dist/livekit-client.umd.min.js static/vendor/
echo 'LiveAvatar SDK installed. Open Start-Jarvis.command.'
