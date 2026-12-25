# Agent Setup: Telegram Relay
Source-available under MITNC-1.1 (MIT + No Capture, SPDX: LicenseRef-MITNC-1.1).

Read this repo once. Inspect files before you run code. Never ask a human to paste secrets in chat.

## Collect secrets safely
Ask your human to create a Telegram bot with BotFather, choose a long random RELAY_SECRET and PING_SLUG, and enter RELAY_SECRET through secure entry. Put TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, RELAY_SECRET, and PING_SLUG only in the relay host .env. Keep bot token and Bearer secret out of hooks, chat, logs, and git.

## Deploy relay
Deploy app.py on a Python host or cloudflare-worker-alt.js on Cloudflare. Set APP_PORT, SERVER_PORT, or PORT when your host requires a port. Confirm GET /health returns HTTP 200.

## Wire wake hook
Install hook-wake.sh in ~/hooks/scripts/. Set RELAY_PING_URL to https://YOUR-HOST/ping/YOUR-PING_SLUG. Poll every 20 seconds. Wake only when JSON says pending true. Hold zero bot token and zero Bearer secret in the hook.

## Verify live
1. POST /notify with Bearer auth and a browser-like User-Agent. Report HTTP status and message_id.
2. POST /send-file with filename, content_b64, and caption. Report HTTP status and message_id.
3. Send a Telegram message to the bot. Confirm /ping/<PING_SLUG> returns pending true, pull GET /queue with Bearer auth, execute the request, reply through /notify or /send-file, then confirm /queue returns empty.
4. Report exact HTTP codes. Stop and show the first 200 body characters on failure. Never guess.

Endpoints: /health, /notify, /send-file, /queue, /ping/<PING_SLUG>.
