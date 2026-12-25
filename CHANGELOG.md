# Changelog

## v1.0.0
- Add /health, /notify, /send-file, /queue, and /ping/<PING_SLUG>.
- Fix colon-token routing through a relay host.
- Fix edge HTTP 403 with explicit User-Agent headers.
- Fix host binding with APP_PORT, SERVER_PORT, and PORT fallback.
- Add zero-secret 20-second hook wake.
- Add Cloudflare Worker alternative and QR generator.
- Verify live HTTP 200 message, file, queue, and empty-queue checks.
