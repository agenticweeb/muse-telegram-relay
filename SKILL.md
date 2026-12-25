# Telegram Relay Skill
Source-available under MITNC-1.1 (MIT + No Capture, SPDX: LicenseRef-MITNC-1.1).
Use this skill when an agent must send Telegram messages/files and wake on inbound Telegram messages. Read AGENTS.md first. Collect RELAY_SECRET through secure entry. Keep secrets on the relay host. Poll /ping/<PING_SLUG> every 20 seconds with a zero-secret hook. Pull /queue with Bearer auth after wake. Reply with /notify or /send-file. Prove /health, /notify, /send-file, and /queue with exact HTTP status codes and message_id values.
