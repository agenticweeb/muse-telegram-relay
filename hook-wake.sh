#!/usr/bin/env bash
set -euo pipefail
source "$HATCH_HOOK_RUNTIME"
# Set RELAY_PING_URL=https://YOUR-HOST/ping/YOUR-PING-SLUG (slug only, no bot token/Bearer)
body=$(curl -fsS --max-time 10 -H 'User-Agent: Mozilla/5.0' "${RELAY_PING_URL:?set RELAY_PING_URL}" || echo '{}')
if echo "$body" | grep -q '"pending": *true'; then wake 'telegram pending' '{}'; else silent 'no pending' '{}'; fi
