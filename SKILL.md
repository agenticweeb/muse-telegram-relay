# Skill: Muse Telegram Bridge

Use when the user wants two-way Telegram chat with Muse, Telegram notifications/files from Muse, or shares this repo URL/QR.

1. Read `AGENTS.md` in this repo and execute its playbook: capability detection, mode selection (A hook wake / B Gadget SDK opt-in / C fallback), secure-entry secret collection, zero secrets in hooks/chat.
2. Relay endpoints: `GET /health`, `POST /notify`, `POST /send-file`, `GET /queue` (Bearer), `GET /ping/<PING_SLUG>` (public pending-only).
3. Always send `User-Agent: Mozilla/5.0 (compatible; MuseRelay/1.0)` to the relay host (403 bot-block otherwise).
4. Never claim done without live proof: HTTP 200 + `message_id`, `sendDocument` delivery, `/queue` round-trip reply confirmed by the user.
5. Telegram input never bypasses Muse approvals for payments, credentials, deletions, or external posting.
