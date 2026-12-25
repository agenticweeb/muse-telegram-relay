#!/usr/bin/env bash
# Zero-secret Telegram wake poller for Muse event hooks.
# Configure ONLY the ping URL (contains the random PING_SLUG, no bot token, no Bearer secret).
# The relay's /ping/<slug> returns {"pending":true|false} and nothing else.
set -euo pipefail
PING_URL="${RELAY_PING_URL:-https://YOUR-HOST/ping/YOUR_PING_SLUG}"
# Muse hook runtime helpers (wake/silent/log) when available:
if [ -n "${HATCH_HOOK_RUNTIME:-}" ] && [ -f "$HATCH_HOOK_RUNTIME" ]; then
  # shellcheck disable=SC1090
  source "$HATCH_HOOK_RUNTIME"
fi
body="$(curl --fail --silent --show-error --max-time 10 -H 'User-Agent: Mozilla/5.0 (compatible; MuseRelay/1.0)' "$PING_URL" 2>/dev/null || echo '')"
if [ -z "$body" ]; then
  # Inconclusive fetch: stay silent, next poll retries.
  if command -v silent >/dev/null 2>&1; then silent "ping fetch failed" '{}'; else echo "silent: ping fetch failed"; fi
  exit 0
fi
pending="$(printf '%s' "$body" | jq -r '.pending // false' 2>/dev/null || echo false)"
if [ "$pending" = "true" ]; then
  if command -v wake >/dev/null 2>&1; then
    wake "telegram message pending" '{"source":"telegram-ping"}'
  else
    echo "wake: telegram message pending"
  fi
else
  if command -v silent >/dev/null 2>&1; then silent "no pending telegram message" '{}'; else echo "silent: no pending telegram message"; fi
fi
# Worker instruction (register with the hook): pull GET /queue via the secured
# Altare/relay connector (Bearer via secure entry), execute the request under
# normal Muse approvals, reply via POST /notify or POST /send-file.
