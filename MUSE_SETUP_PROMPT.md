# Paste this into your Muse

Wire up my Telegram relay so you can send me messages and files on Telegram.

Facts:
- Relay base URL: https://YOUR-RELAY.example.com (I will give you the real one)
- Endpoints: GET /health (no auth), POST /notify {"text": "..."},
  POST /send-file {"filename": "...", "content_b64": "...", "caption": "..."},
  GET /queue (returns Telegram getUpdates, offset handled server-side).
- All except /health need header: Authorization: Bearer <RELAY_SECRET>

Rules:
1. Prompt me for RELAY_SECRET via SECURE ENTRY only — never ask me to paste
   it in chat, never print it, never write it to a file or log.
2. Store it through the platform's credential flow with bearer_header
   placement for my relay host, and call the relay through a small helper
   that injects the credential — do not hardcode the secret anywhere.
3. Prove it live: send 1 status message via /notify and 1 small test file
   via /send-file, then show me the exact HTTP status and Telegram
   message_id from each response. If you get 403, print the response body
   (first 200 chars) before guessing — 403 unauthorized means secret
   mismatch; a Cloudflare/bot-block body means add a browser-like
   User-Agent header.
4. Use /send-file (sendDocument) whenever you deliver me a PDF, PNG, ZIP,
   CSV or report, in addition to attaching it in chat.
5. For two-way commands, poll GET /queue when I ask or on a schedule I
   approve; act only on messages from my chat. Polling latency is fine —
   do not set up webhooks or new accounts without asking.
6. Never send outbound messages to anyone else through this relay. It only
   talks to my own Telegram chat.
