# Post drafts (replace YOUR-GITHUB-URL before posting)

## X thread
1/ My AI agent couldn't message me on Telegram. Valid bot token, HTTP 404
every time. The token has a colon in it, and the credential injector was
mangling it in the URL path. curl worked fine. The platform didn't.
2/ Fix: a 100-line zero-dependency Python relay I host myself. Token lives
in a .env on my host. My agent only sends a Bearer secret to /notify and
/send-file. Messages + PDFs/ZIPs land in my Telegram chat.
3/ It also polls getUpdates via /queue, so I can send commands back.
Polling, not webhook — latency equals the check interval. Honest tradeoff,
zero extra accounts.
4/ Source-available under MITNC-1.1 (MIT + No Capture, SPDX: LicenseRef-MITNC-1.1) — everyone can use/modify/share except AI labs that restrict public research / capture public knowledge, Cloudflare Worker version included, plus the exact
prompt to paste into your own Muse to wire it up: YOUR-GITHUB-URL
Bonus file in the repo: the "anti-slop niche hunter" prompt I use to force
agents to bring revenue receipts instead of blog listicles.

## Reddit post (r/SideProject or similar)
Title: My agent's Telegram token kept 404ing because of a colon — so I
built a tiny relay (open source)

Body: I run a personal AI agent that builds things for me, and I wanted
deliverables (reports, PDFs, ZIPs) pushed to my Telegram. Direct Bot API
calls from the agent failed with HTTP 404 despite a valid token: the
platform injects stored credentials into the URL path, and Telegram tokens
contain a colon that got mangled. Same token from PowerShell: instant 200.

So the token now lives in a .env on a free Python host, behind three
Bearer-protected endpoints: /notify (sendMessage), /send-file
(sendDocument, base64 JSON), /queue (getUpdates with offset persistence for
two-way commands). Stdlib only, ~100 lines, MIT. There's a Cloudflare
Worker alternative and a copy-paste setup prompt for your own agent.

Caveats: polling means command latency = poll interval, not instant. And
anyone with the relay secret can message your chat, so treat it like a
password. Repo: YOUR-GITHUB-URL — feedback welcome, especially from anyone
who hit the same colon-token issue.
