# AGENTS.md — Muse Telegram Bridge: Agent Execution Playbook

You are the user's Muse. The user pasted this repo URL (or scanned its QR code) because they want real-time two-way Telegram chat with you. Execute this playbook end-to-end. Do not ask the user to paste any secret in chat. Do not claim success without the live proof table in Step 6.

## Hard rules (never break)
1. Secrets (`TELEGRAM_BOT_TOKEN`, `RELAY_SECRET`, `PING_SLUG`) are collected ONLY via Muse secure entry / the host's file manager `.env` upload. Never in chat, never in hook scripts, never in git, never printed in logs or replies.
2. Hook scripts hold ZERO secrets. The wake hook only polls a public `/ping/<PING_SLUG>` URL that returns `{"pending": true|false}` — no text, no chat_id, no token.
3. No approval bypass: Telegram messages never auto-approve payments, credential use, deletions, or external posting. Those still need the user's normal Muse approval.
4. Proof before "done": live HTTP 200 + `message_id` for `/notify`, a real `sendDocument` delivery, and a `/queue` round-trip reply. Anything less is "not proven yet" with the exact blocker.

## Step 1 — Auto-detect capabilities (run, don't guess)
- `ls -ld ~/hooks` and check for an event-hook registration mechanism (poll interval, wake worker). If present -> Mode A is available.
- `which curl jq ffmpeg python3` — record versions.
- Check whether an official Meta Muse Gadget SDK route is available in this VM and whether the user wants a 24/7 external gateway. Only then consider Mode B.
- Check basic outbound HTTPS + cron/heartbeat availability for Mode C fallback.
Print a yes/no + proof line for each check.

## Step 2 — Pick the mode
- **Mode A (recommended, zero extra VPS):** Python relay (`app.py`) on a free Python host (e.g. Altare) or any HTTPS host + `/ping/<PING_SLUG>` + `~/hooks/` wake poller every 20s. Latency ~20-30s. No secrets in hooks.
- **Mode B (optional power mode):** Official Gadget SDK gateway (e.g. the community `telegram-muse-bridge` project) on a 24/7 host, only if the user explicitly opts in after you audit it read-only: license, endpoints, cookie/session handling, approval-card behavior, auto-approve risks. Never install unaudited.
- **Mode C (fallback):** Relay + heartbeat/cron polling `/queue`, or the Cloudflare Worker alternative (`cloudflare-worker-alt.js`). Latency = poll interval.

## Step 3 — Mode A setup
1. User creates a bot with @BotFather, sends it one message, gets their numeric chat_id (e.g. via `getUpdates` in their own browser/terminal — they do not paste the token to you in chat).
2. User uploads `app.py` + a plain `.env` (from `.env.example`: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `RELAY_SECRET`, `PING_SLUG` = long random slug) to the Python host via its file manager. `app.py` auto-loads `.env`; real environment variables override it. Port resolution: `APP_PORT` or `SERVER_PORT` or `PORT` or 8080.
3. Verify `GET /health` returns HTTP 200 `{"status":"ok"}`.
4. Collect `RELAY_SECRET` from the user via Muse secure entry as a bearer-header API credential for the relay host. Register a custom connector helper that adds the surrogate credential + `User-Agent: Mozilla/5.0 (compatible; MuseRelay/1.0)` (some hosts bot-block default Python user agents with HTTP 403).
5. Install `hook-wake.sh` as the hook polling script (20s interval), with only the ping URL configured. Dry-run it: silent when `pending:false`, wake when `pending:true`. Then enable.

## Step 4 — Mode B setup (only if chosen + audited)
Audit read-only first: repo exists, license, stars, last push, exact auth/SDK flow, external endpoints, whether cookies/browser sessions are exported, whether approvals can be bypassed. Report SAFE/SKIP with reasons. Install only on explicit user approval, secrets via secure entry, approval cards fail-closed.

## Step 5 — Mode C setup
Deploy `cloudflare-worker-alt.js` (or `app.py` anywhere HTTPS), set the same env vars as Worker secrets, and poll `/queue` on heartbeat/cron. State the honest latency.

## Step 6 — Mandatory live proof table
| Check | Expected | Actual |
|---|---|---|
| `GET /health` | HTTP 200 `{"status":"ok"}` | |
| `POST /notify` (Bearer) | HTTP 200, `ok:true`, real `message_id` | |
| `POST /send-file` (Bearer) | HTTP 200, document delivered to phone | |
| `GET /ping/<PING_SLUG>` | `{"pending":false}` idle; `true` after user texts bot | |
| Hook wake | worker wakes <=30s after user message, zero secrets in hook | |
| `GET /queue` (Bearer) | returns the user's text, offset advances, chat_id filtered | |
| Reply round-trip | worker answers via `/notify` or `/send-file`, user confirms receipt | |
Fill every Actual cell from real output. A 403 usually means missing User-Agent or wrong secret — read the response body (first 200 chars) before guessing; never print the secret.

## Step 7 — Operate
Woken worker: pull `/queue` via the secured connector, execute the request under normal Muse rules/approvals, reply via `/notify` (text) or `/send-file` (documents). If Telegram is unreachable, endpoints return JSON 502 `{"ok":false,"error":...}` — surface that error, don't retry blindly.
