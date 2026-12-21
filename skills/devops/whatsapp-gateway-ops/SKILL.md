---
name: whatsapp-gateway-ops
description: "Use when WhatsApp sends fail or the bridge stops answering."
version: 1.0.0
author: Johnny
license: MIT
metadata:
  hermes:
    tags: [whatsapp, gateway, bridge, outbound, johnny]
    category: devops
---

# WhatsApp Gateway Ops (Greg's self-chat bridge)

## When to Use

- Greg asks to send a WhatsApp message to an external contact (cab vendor, hotel, anyone) from
  his own number
- Verifying or troubleshooting the Baileys bridge (send failures, session, port discovery)

## When Johnny stops responding (bridge goes quiet)

Fast path before any deep dive:

- **`/health` \"connected\" is stale state — never the verdict.** A zombie socket (TCP
  ESTABLISHED, app-level dead) still reports connected. Judge by `bridge.log` activity instead:
  tail it and compare its mtime with `date`.
- **`"timed out waiting for message"` = keepalive ping unanswered.** It fires periodically and
  usually self-heals; a trailing one followed by 10+ min of total log silence means the socket
  stalled into a zombie and inbound is dead until a restart.
- **Use the /send discriminator to split inbound vs outbound.** POST a test message to the
  self-chat LID; bridge `success:true` only proves handoff to the socket — only Greg seeing it on
  his phone proves delivery. It arrived → inbound problem (matcher). It didn't → sick session.
- **A Meta 500 retry wall (`"statusCode":500` every ~10 min, name `regular`/`regular_low`) means
  the session is poisoned** — Meta keeps re-requesting the retry, so it survives every restart.
  Restarts will NOT fix it; the fix is deleting the session and re-pairing.
- **Accepted messages leave NO line in bridge.log** — only rejected/ignored ones are logged, so
  silence never proves a test message didn't arrive. To see the self-chat matcher's decisions,
  restart the service with `WHATSAPP_DEBUG=1` (`systemctl set-environment WHATSAPP_DEBUG=1`) and
  read the `self_chat_check` debug events.
- **Restart/kill of the gateway or bridge is guard-blocked inside agent sessions, even over ssh**
  — hand Greg the exact command instead. A watchdog therefore must be a plain systemd timer +
  root shell script on the server (outside Hermes); an agent cron job cannot restart the service
  and its heredoc scripts get blocked.

Full server-side diagnostic ladder, log-signal table, and the verified re-pair runbook:
`references/bridge-debugging.md` (QR watcher script: `scripts/pair_qr_watch.py`).

## Gateway service down (cron and messaging both dead)

Distinct from a zombie bridge: the whole systemd unit is down, so WhatsApp, Telegram, AND cron
are silent together. Signals and forensics:

- `hermes cron list` on the server shows jobs with 'Overdue … has not fired; is the scheduler
  running?' — the cron scheduler dies with the gateway, so overdue jobs are the earliest signal.
- `systemctl is-active hermes-gateway-johnny` → failed. The crash-loop pattern is visible in
  `/root/.hermes/profiles/johnny/logs/gateway-exit-diag.log` (start / asyncio.run.returned
  success:false / exit_nonzero triples every few hours); after enough restarts systemd gives up
  (Active: failed) and the unit stays failed across reboots until manually restarted.
- Restart is Greg's action (guard-blocked in agent sessions) — hand him the exact command.
  After restart cron dispatches catch-up runs for every missed fire.
- Delivery error 'WhatsApp bridge on port 3000 serves another profile's session' means the
  bridge process is bound to a different profile than the cron job's deliver target — fix the
  deliver channel or the bridge binding, never the message content.
- journalctl for the unit may be rotated (no entries for the failure window) — the exit-diag
  log is the surviving source of the crash pattern.

## Architecture

- Bridge log on the Hetzner server lives at
  `/root/.hermes/profiles/johnny/whatsapp/bridge.log` (NOT `logs/bridge.log`); the bridge's
  stdout/stderr IS this file, so pairing QR payloads also land here.
- The WhatsApp platform is a Baileys bridge linked to Greg's OWN WhatsApp account, running in
  `--mode self-chat`: inbound = Greg's "Message Yourself" thread only.
- Find the live process and its port: `ps aux | grep bridge.js` — shows `--port` (default 3000)
  and `--session` (profile-scoped, e.g. ~/.hermes/profiles/johnny/whatsapp/session).
- REST API on localhost:<port>: POST `/send` {chatId, message, replyTo?, mentions?},
  `/send-media` {chatId, filePath, mediaType?}, `/edit`, `/typing`, `/read`.

## Self-chat matcher rejects Greg's messages (silent — everything looks up)

Observed failure: Greg's messages start arriving under a self-chat thread whose LID the
matcher does not recognise (`self_chat_check matched:false` + `self_chat_mismatch`, chatId ==
senderId == the new `…@lid`). Gateway runs, `/health` says connected, queue empty, zero
inbound lines in gateway.log: Johnny is "down" while everything looks healthy. Signals:
(1) `matched:true` events stop and `matched:false` events start; (2) a new
`session-<newLid>_<dev>.json` appears in the session dir (the bridge exchanged keys with a
new device identity — its mtime dates the flip); (3) creds.json `me.lid` may be unchanged.
Fix = re-pair the session. Do NOT trust a mechanism story: a fresh pairing returns the SAME
base LID with a new device suffix (`:94` → `:97`), yet re-pairing has empirically restored
matching — so after pairing, VERIFY where Greg's messages land (watch `ignored`/queued
events, or read `/messages` on a temporarily-owned bridge) before declaring victory.

Do NOT "harden" the matcher with `chatId === senderId` alone: in a 1:1 DM the chatId IS the
stranger's JID, so that predicate accepts every stranger DM. Any hardening must additionally
prove the sender is a device of the account (device list / fromMe). Not applied upstream.

The same "500 wall" table row also has a missing-key variant: `failed to find key "AAAAA…" to
decode mutation` + `blocked on missing key from v…, parking after 2 attempts` = the session's
key store lacks an app-state-sync-key Meta references (session dir's newest
`app-state-sync-key-*` file is weeks old). Doesn't block live messaging, but chronic; re-pair
clears it along with the matcher mismatch.

## Re-pairing the bridge

- **Deleting the session dir + restarting the gateway does NOT produce a QR** on current
  code: the adapter reports "not paired" and PARKS the platform (gateway DEGRADED, no bridge
  spawned). Pair via `hermes whatsapp` (interactive TTY wizard), the dashboard, or by running
  the bridge directly (reference runbook).
- **Session path trap:** the adapter resolves `get_hermes_dir("platforms/whatsapp/session",
  "whatsapp/session")` — the legacy `whatsapp/session` path wins only while it HAS content;
  moving it aside flips resolution to `platforms/whatsapp/session` and the gateway reports
  "not paired" there. The `hermes whatsapp` wizard pairs into the LEGACY path. Read which
  path the gateway error names before acting; keep the session in one place.
- **Pair-only creds race:** `bridge.js --pair-only` exits ~2s after `open` and can leave
  `creds.json` 0 bytes (async save never lands) even though Meta registered the device.
  After ANY pairing, `stat -c %s …/creds.json` and parse it BEFORE restarting the gateway; a
  0-byte file means scan again. Running the bridge in SERVER mode (stays alive) guarantees
  the flush.
- Full verified runbook + QR-to-Greg's-screen technique:
  `references/bridge-debugging.md` and `scripts/pair_qr_watch.py`.

## Sending to an external contact

1. Confirm with Greg first — external outbound is approval-gated, every time (same rule as email).
2. Build the JID: country code + number + `@s.whatsapp.net` (e.g. 917478493874@s.whatsapp.net).
3. Write the message JSON to a scratch file, then POST:
   `curl -s -m 45 -X POST http://localhost:<port>/send -H 'Content-Type: application/json' -d @file.json`
4. VERIFY the response: `{"success":true,"messageId":"3EB..."}` — a real WhatsApp message id
   means the socket accepted it. Report to Greg with the id; never claim sent on HTTP 200 alone.
5. Tell Greg the vendor's reply lands on HIS phone, not in this chat — self-chat mode drops
   inbound stranger DMs by design, so replies never reach the agent.

## Pitfalls

- Sends come from Greg's own number with his identity — never send anything he didn't approve in
  writing, and keep the message factual (dates, prices, asks), not commitments.
- If /send returns an error ("not a contact" class), the number likely isn't on WhatsApp — fall
  back to giving Greg the number to call, or the vendor's website form. Don't retry-loop.
- The vendor's reply thread lives in Greg's own WhatsApp, invisible to the agent — remind him
  where it lands so he doesn't wait for it in the agent chat.
- The bridge auto-splits long messages (splitLongMessage) — no need to pre-chunk text.
- Greg silences WhatsApp notifications on his phone — for anything time-critical, mirror the ping to Telegram too; WhatsApp alone can sit unread. Full reminder/escalation rules: user-interaction-style skill.
- Greg's WhatsApp voice notes arrive un-transcribed at
`~/.hermes/profiles/johnny/cache/documents/native-inputs/<hash>/aud_*.ogg` — transcribe manually
(Scribe module in /opt/ara); see `references/voice-note-transcription.md`.
- Gateway chat history is NOT recoverable from disk or reliably from session_search: the Baileys
session dir stores only cryptographic key material. If context from a past WhatsApp conversation
is missing (dates, vendor numbers), check once, then re-ask Greg instead of digging.
