# Post drafts (replace YOUR-GITHUB-URL before posting)

## X thread
1/ My Muse can now text me on Telegram — and my Telegram replies wake it up in ~30s. No VPS. Here's the setup + repo: YOUR-GITHUB-URL
2/ Why: Muse's native Telegram connector 404s on bot tokens (the colon in the token breaks URL path-segment credential placement). So the token lives in a .env on a free Python host instead.
3/ Architecture: tiny stdlib relay (/notify, /send-file, /queue) + a public /ping/<random-slug> that returns only {"pending":true|false}. A zero-secret hook polls ping every 20s and wakes Muse. No token in hooks, no secrets in chat.
4/ Muse can send documents (PDFs, zips, screenshots) straight to my phone via sendDocument, and I can reply with commands from Telegram.
5/ Agent-first: paste the repo URL (or scan the QR) into your Muse — AGENTS.md makes it auto-detect hooks vs Gadget SDK vs fallback, collect secrets via secure entry, and prove live HTTP 200 + message_id before claiming done.
6/ Honest limits: ~20-30s latency (polling, not webhook), source-available under MITNC-1.0 (not OSI open source). Repo: YOUR-GITHUB-URL

## Reddit post
Title: Two-way Telegram for Muse without a VPS (relay + zero-secret hook wake) — MITNC-1.0

Muse's native Telegram connector kept returning HTTP 404 for me — bot tokens contain a colon, which breaks when the credential is placed in a URL path segment. I built a tiny stdlib-only Python relay instead: token stays in a .env on a free host, Muse talks to it with a Bearer secret for /notify, /send-file (sendDocument) and /queue. For inbound, a public /ping/<random-slug> endpoint returns only {"pending":true|false}; a hook in the Muse VM polls it every 20s with zero secrets and wakes a worker when I message the bot. Latency is ~20-30s — polling, not magic.

The repo is agent-first: paste the URL or scan the QR and your Muse reads AGENTS.md, auto-detects the best mode (hook wake / Gadget SDK / Cloudflare Worker fallback), collects secrets via secure entry, and must show live proof before calling it done. Source-available under MITNC-1.0 (not OSI). Feedback welcome, especially from anyone who hit the same 404.
