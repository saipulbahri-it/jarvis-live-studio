#!/bin/bash
cd "$(dirname "$0")" || exit 1
if ! command -v python3 >/dev/null; then
  echo 'Install Python 3.10+ from python.org, then run again.'
  read -r -p 'Press Enter to close.'; exit 1
fi
exec python3 server.py
