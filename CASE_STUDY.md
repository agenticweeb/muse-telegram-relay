# Case Study
- Native connector path returned HTTP 404 because bot tokens contain a colon and path placement broke routing.
- Relay solved routing by holding the bot token only on the relay host.
- First relay calls returned HTTP 403 because the edge blocked the default Python User-Agent.
- Adding a browser-like User-Agent restored HTTP 200.
- Host bound the wrong port until code checked APP_PORT, SERVER_PORT, then PORT.
- Hooks cannot hold secrets, so /ping/<PING_SLUG> returns only pending true/false.
- Authenticated /queue pulls messages, filters the owner chat, and advances offset.
- Live proof: /notify HTTP 200 with message_id, /send-file HTTP 200 with message_id, /queue HTTP 200, empty queue after pull.
- Wake latency runs about 20-30 seconds with 20-second polling.
