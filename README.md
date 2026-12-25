# Muse Telegram Bridge (MITNC-1.0)

Real-time two-way Telegram chat for Meta Muse users: your Muse sends you messages and files on Telegram, and your Telegram replies wake your Muse in ~20-30 seconds. Zero extra VPS required in the recommended mode. Stdlib-only Python relay, zero pip dependencies.

> License: source-available under MITNC-1.0 (MIT + No Capture) — see `LICENSE`. This is NOT OSI Open Source. Everyone can use/modify/share except parties the license excludes (AI labs that restrict public research / capture public knowledge). Note: replace `REPLACE_USER` in `make_qr.py`/QR links with your GitHub username after publishing.

## Why this exists: the native 404 bug
Muse's native custom-connector credential flow can place an API key in a URL path segment. Telegram bot tokens contain a colon (`123456:ABC-...`). When the token is substituted into `https://api.telegram.org/bot<TOKEN>/sendMessage` through that path-segment placement, the request returns HTTP 404 even with a valid token and a connected credential. This relay sidesteps it: the token lives only in a `.env` on your own tiny host, and Muse talks to the relay with a normal Bearer secret.

## Architecture (Mode A, recommended)
```
You (Telegram app) <-> Telegram Bot API <-> app.py relay (free Python host, .env secrets)
                                                ^  /notify /send-file /queue (Bearer RELAY_SECRET)
                                                |  /ping/<PING_SLUG> (public, returns only {"pending":bool})
Muse VM: hook polls /ping every 20s (ZERO secrets) -> pending:true wakes worker
         worker pulls /queue via secured connector -> executes -> replies /notify or /send-file
```
Modes: A = relay + hook wake (~20-30s). B = optional official Gadget SDK 24/7 gateway (audit first, explicit opt-in). C = relay/Cloudflare Worker + heartbeat polling (latency = poll interval). Your Muse auto-detects via `AGENTS.md` — paste this repo URL to it and it does the setup.

## 15-minute setup (Mode A)
1. Create a bot with @BotFather; send it a message; note your numeric chat_id.
2. Pick a free Python host (e.g. Altare Always Free) or any HTTPS host. Upload `app.py` and a `.env` copied from `.env.example` with `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, a long random `RELAY_SECRET`, and a long random `PING_SLUG`. Never commit `.env`.
3. Restart the app; check `GET https://YOUR-HOST/health` -> `{"status":"ok"}`.
4. Paste this repo URL to your Muse. It will: detect `~/hooks/`, ask for `RELAY_SECRET` via secure entry (never chat), install the zero-secret wake hook, and run the live proof table.
5. Text your bot. Within ~30s your Muse wakes, reads `/queue`, and replies on Telegram.

## Test commands
Bash:
```bash
curl -s https://YOUR-HOST/health
curl -s -X POST https://YOUR-HOST/notify -H "Authorization: Bearer $RELAY_SECRET" -H "Content-Type: application/json" -H "User-Agent: Mozilla/5.0" -d '{"text":"hello from relay"}'
curl -s https://YOUR-HOST/ping/YOUR_PING_SLUG
curl -s https://YOUR-HOST/queue -H "Authorization: Bearer $RELAY_SECRET" -H "User-Agent: Mozilla/5.0"
```
PowerShell:
```powershell
Invoke-RestMethod https://YOUR-HOST/health
Invoke-RestMethod -Method Post https://YOUR-HOST/notify -Headers @{Authorization="Bearer $env:RELAY_SECRET"} -ContentType "application/json" -Body '{"text":"hello from relay"}'
Invoke-RestMethod https://YOUR-HOST/ping/YOUR_PING_SLUG
```
Success = HTTP 200 with `"ok": true` and a real `message_id`.

## Endpoints
- `GET /health` -> `{"status":"ok"}` (public)
- `POST /notify` Bearer, JSON `{"text":"..."}` -> Telegram `sendMessage`
- `POST /send-file` Bearer, JSON `{"filename":"x.pdf","content_b64":"...","caption":"..."}` -> Telegram `sendDocument` (filename sanitized, caption CR/LF stripped)
- `GET /queue` Bearer -> pending messages from your chat_id only; advances `offset.txt`
- `GET /ping/<PING_SLUG>` public -> only `{"pending":true|false}`; 404 if slug unset/wrong; never exposes text/chat_id/token, never advances offset
- Telegram failures return JSON 502 `{"ok":false,"error":"..."}`.

## Troubleshooting
- **HTTP 404 on native Telegram connector:** the colon-token path bug above — use this relay.
- **HTTP 403 from relay host:** usually bot-blocking of the default Python user agent. Send `User-Agent: Mozilla/5.0 (compatible; MuseRelay/1.0)`. Read the response body before assuming a bad secret.
- **403 unauthorized from relay:** Bearer secret mismatch — the secure-entry value must exactly match `.env` `RELAY_SECRET`; redeploy after editing `.env`.
- **`chat not found`:** wrong `TELEGRAM_CHAT_ID`, or you never messaged the bot first. Message the bot, re-check the id.
- **App won't bind / wrong port:** port resolution is `APP_PORT` or `SERVER_PORT` or `PORT` or 8080. Some hosts (Altare) allocate `SERVER_PORT` — don't hardcode.
- **Ping always false:** `PING_SLUG` unset (404), wrong slug in hook, or messages filtered out because chat_id doesn't match.
- **Latency:** Mode A is polling, ~20-30s, not instant webhook. Mode B gateway wake is similar. Anyone promising instant is overselling.

## Files
`AGENTS.md` agent playbook · `SKILL.md` skill entry · `llms.txt` index · `app.py` relay · `hook-wake.sh` zero-secret poller · `cloudflare-worker-alt.js` Worker alternative · `make_qr.py` QR generator · `ANTI_SLOP_NICHE_HUNTER_PROMPT.md` bonus research prompt · `POST_DRAFTS.md` launch drafts.
