# muse-telegram-relay

Send yourself Telegram messages and files (PDFs, PNGs, ZIPs) from your Muse
agent — and optionally poll for commands you send back — through a tiny relay
you host yourself. Python 3 standard library only, zero dependencies.
Cloudflare Worker alternative included.

## Why a relay? The native 404 bug

Telegram bot tokens contain a colon (`123456:ABC...`). When an agent platform
injects a stored credential into a URL path segment
(`https://api.telegram.org/bot<TOKEN>/sendMessage`), the colon can get
percent-encoded or mangled by the credential surrogate, so Telegram returns
**HTTP 404** even though the token is valid. The same token works fine from
curl/PowerShell. This relay sidesteps it: the token lives in a `.env` file on
your own host, and your agent only ever sends a simple Bearer secret to the
relay. No colon ever travels through credential injection.

## Endpoints

| Route | Auth | Body | Does |
|---|---|---|---|
| `GET /health` | none | — | `{"status":"ok"}` |
| `POST /notify` | Bearer | `{"text":"..."}` | Telegram `sendMessage` to your chat |
| `POST /send-file` | Bearer | `{"filename":"a.pdf","content_b64":"...","caption":"..."}` | Telegram `sendDocument` |
| `GET /queue` | Bearer | — | Telegram `getUpdates`, offset persisted in `offset.txt` |

## Setup (15 minutes)

1. **Create a bot**: message @BotFather on Telegram → `/newbot` → save the token.
2. **Get your chat ID**: message your new bot once, then open
   `https://api.telegram.org/bot<TOKEN>/getUpdates` in a browser and read
   `message.chat.id`.
3. **Pick a host** (free tiers work):
   - Any Python host (e.g. Altare, Render, a VPS): upload `app.py`, create a
     plain `.env` file next to it from `.env.example`, set startup to
     `python3 app.py`. The app auto-loads `.env` from its own folder;
     real environment variables override it. It listens on `$PORT`
     (or `$SERVER_PORT`, default 8080).
   - Or Cloudflare Workers: paste `cloudflare-worker-alt.js`, set the three
     secrets in the dashboard. Note: the Worker `/queue` is stateless —
     pass `?offset=N` and store the next offset yourself.
4. **Invent a relay secret**: any long random string. This is what your agent
   sends as `Authorization: Bearer <RELAY_SECRET>`. Put the same value in
   `.env` and in your agent's secure credential entry — never in chat.
5. **Wire your agent**: paste `MUSE_SETUP_PROMPT.md` into your Muse.
6. **Test** (below). You should get a Telegram message, then a file.

## Test commands

Bash:
```bash
curl https://YOUR-RELAY.example.com/health
curl -X POST https://YOUR-RELAY.example.com/notify \
  -H "Authorization: Bearer $RELAY_SECRET" -H "Content-Type: application/json" \
  -d '{"text":"relay works"}'
# file send (base64 JSON):
python3 - <<'PY'
import base64, json, os, urllib.request
body = json.dumps({"filename":"hello.txt","caption":"test",
  "content_b64": base64.b64encode(b"hello").decode()}).encode()
req = urllib.request.Request("https://YOUR-RELAY.example.com/send-file", data=body,
  headers={"Authorization":"Bearer "+os.environ["RELAY_SECRET"],"Content-Type":"application/json"})
print(urllib.request.urlopen(req).read())
PY
```

PowerShell:
```powershell
Invoke-RestMethod https://YOUR-RELAY.example.com/health
Invoke-RestMethod -Method Post https://YOUR-RELAY.example.com/notify `
  -Headers @{Authorization="Bearer $env:RELAY_SECRET"} -ContentType "application/json" `
  -Body '{"text":"relay works"}'
```

## Two-way commands: polling, honestly

`/queue` calls Telegram `getUpdates` and persists the offset, so each update
is delivered once. Your agent polls on whatever cadence it runs (a scheduled
check every few minutes, or on demand). That is **not instant** like a
webhook — expect latency equal to your polling interval. It is simple,
needs no public webhook registration, and is plenty for "send me status /
run X" style commands. If you need instant replies, register a Telegram
webhook to a host that can wake your agent; that is out of scope here.

## Security notes

- `.env` is gitignored. Never commit real tokens. Rotate the bot token via
  BotFather `/revoke` if it ever leaks, and change `RELAY_SECRET` too.
- Anyone with `RELAY_SECRET` can message your chat via the relay — treat it
  like a password, use HTTPS only.
- The relay only ever sends to your one `TELEGRAM_CHAT_ID`.

Source-available under MITNC-1.1 (MIT + No Capture, SPDX: LicenseRef-MITNC-1.1) — everyone can use/modify/share except AI labs that restrict public research / capture public knowledge. See `ANTI_SLOP_NICHE_HUNTER_PROMPT.md` for the research prompt
that produced the launch-directory project this relay was built for.
