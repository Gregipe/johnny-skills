# WhatsApp Bridge Debugging (Hetzner, profile johnny)

Diagnostic ladder for "Johnny isn't responding on WhatsApp". Run steps in order — each one
narrows the failure. All commands are `ssh root@46.224.132.99 '...'`.

## Ladder

1. **Confirm what actually restarted.** `systemctl show hermes-gateway-johnny -p
   ActiveEnterTimestamp,NRestarts,MainPID --no-pager` — an old ActiveEnterTimestamp means Greg's
   "restart" never landed.
2. **Check bridge.log freshness.** `tail` it and `stat -c %y` it against `date -u`. Log silence
   + a trailing keepalive warning = stalled socket (see table).
3. **Verify the bridge is a child of the CURRENT gateway.** `ps -o pid,ppid,lstart,cmd -p
   $(pgrep -f bridge.js)` vs MainPID. An orphaned bridge survives service restarts, keeps port
   3000, and the new bridge dies EADDRINUSE-fatal — so "restarted" does not mean "fresh socket".
4. **Is the gateway polling?** `ss -tnp | grep :3000` — one long-poll ESTAB from the `hermes`
   process = healthy bridge→gateway pipe.
5. **Queue state.** `curl -s -m 6 http://127.0.0.1:3000/messages` — `[]` when healthy. NOTE:
   this call DRAINS the queue (splice), so read the result but expect it to be empty.
6. **Outbound discriminator.** `curl -s -m 20 -X POST http://127.0.0.1:3000/send -H
   'Content-Type: application/json' -d '{"chatId":"<selfLid>@lid","message":"bridge-test
   <ts>"}'`, then ask Greg if he saw it on his phone. Bridge success ≠ delivered.
7. **Inbound evidence.** `agent.log` for turn lines (agent core alive?), `bridge.log` `ignored`
   events (socket receiving strangers' traffic — proves inbound socket works, only your own
   messages are filtered silently).

## Log-signal table

| Signal | Meaning | Action |
|---|---|---|
| `timed out waiting for message` | keepalive ping unanswered | periodic + self-healing is normal; trailing one + 10 min silence = zombie socket |
| `Connection closed (reason: 500)` then fast reconnect | Meta server-side close | fine if traffic resumes; zombie right after = sick session |
| `"name":"regular"/"regular_low"` + `statusCode:500` every ~10 min | Meta refusing a send and re-requesting it across restarts | session poisoned → delete session, re-pair |
| `/health` connected but zero log writes | zombie socket (TCP up, app dead) | restart, or re-pair if it keeps recurring |
| `ignored … self_chat_mode_rejects_non_self` with chatId == senderId == Greg's LID | self-chat matcher misidentifying Greg | `WHATSAPP_DEBUG=1` restart, read `self_chat_check` events |
| `WhatsApp is enabled but not paired (no creds.json at …)` + gateway DEGRADED | session dir missing/empty at the RESOLVED path → platform parked, NO bridge spawned, no QR | pair (wizard / dashboard / direct bridge), then gateway restart |
| Zomato OAuth tracebacks flooding logs | unrelated MCP token loop | `hermes mcp login zomato` interactively |

## Internals

- **Self-chat matcher**: a message is accepted only if chatId matches `sock.user.id` (phone JID)
  or `sock.user.lid` (LID). `creds.json` `me.id`/`me.lid` carry a device suffix (`:94`) that
  message chatIds do NOT carry; the matcher strips `@…` then compares, so suffix mismatch breaks
  it. Self-chat LID for `/send` = `me.lid` minus the device suffix (e.g. `37039848317007@lid`).
- Accepted messages write no log line; enable `WHATSAPP_DEBUG=1` to log matcher decisions
  (`self_chat_check` with `matched`, `accountId`, `accountLid`). Debug restart is one Greg-side
  command: `systemctl set-environment WHATSAPP_DEBUG=1 && systemctl restart
  hermes-gateway-johnny`.
- Two node processes holding Meta sockets is NORMAL: the ARA sidecar
  (`ara-whatsapp-sidecar.service`) runs its own Baileys session. Check `cgroup` via
  `/proc/<pid>/cgroup` before suspecting a zombie bridge duplicate.
- Server-side bridge copies may predate the repo's bearer-auth on routes (`/messages`, `/send`
  unauthenticated) — check the route code before assuming a token is needed.

## Fixes

- **Zombie socket / occasional stall**: restart the service (Greg's shell). Recurring stalls
  point to session sickness → re-pair.
- **Poisoned session (500 wall)**: delete the session dir and re-pair. This is the standard
  remedy for Meta retry-request loops, since the retry state lives server-side and survives
  restarts. Verified: a fresh re-pair cleared the missing-key 500 wall AND restored
  matcher-matching in the same move — restarts alone never do.
- **Watchdog against future stalls**: a plain systemd timer + root shell script checking
  `bridge.log` mtime, restarting after N minutes of silence with a restart-cooldown. Must be a
  systemd unit, not a Hermes cron job: the guard blocks gateway restarts and heredoc scripts
  from agent contexts, but a systemd unit runs outside Hermes entirely.

## Re-pair runbook (verified end-to-end)

0. Greg stops the service and moves the session aside (agent sessions cannot restart the
   gateway — the guard blocks `systemctl restart` with "Run hermes gateway restart from a
   separate shell"):
   `systemctl stop hermes-gateway-johnny` then
   `mv /root/.hermes/profiles/johnny/whatsapp/session /root/.hermes/profiles/johnny/whatsapp/session.bak-$(date +%F)`.
1. Pick a pairing surface:
   - `hermes --profile johnny whatsapp` — interactive TTY wizard, pairs into the LEGACY
     `profiles/johnny/whatsapp/session` path, runs the bridge `--pair-only` (subject to the
     creds race above).
   - Dashboard `https://46.224.132.99:8081` (Caddy basicauth) → WhatsApp → re-pair.
   - Direct + scriptable (preferred from an agent session) — SERVER mode so the process
     stays alive and creds.json flushes for sure:
     `cd /root/.hermes/hermes-agent/scripts/whatsapp-bridge && HERMES_WHATSAPP_BRIDGE_TOKEN=$(openssl rand -hex 16) WHATSAPP_MODE=self-chat nohup /root/.hermes/tools/node-*/bin/node bridge.js --pair-json --session /root/.hermes/profiles/johnny/whatsapp/session > /tmp/wa-pair.log 2>&1 &`
     `--pair-json` emits `{"event":"qr","qr":"..."}` JSON lines on stdout, refreshing
     ~every 60s until scanned. (nohup+ssh may leave the ssh channel hanging — the process
     is fine; verify with `pgrep -a node | grep bridge`.)
2. Hand the QR to Greg without him touching the server: run the skill script
   `scripts/pair_qr_watch.py <host> <remote-log>` on the Mac — it polls the remote log,
   renders each fresh QR as a PNG, pops it on Greg's screen with `open` (Preview), and exits
   when `connected` appears. Greg only scans. The QR payload is also a wa.me link;
   scanning with the phone camera is the proven path.
3. VERIFY creds before any restart:
   `stat -c %s .../session/creds.json` and parse `me.id`/`me.lid` — a 0-byte creds.json
   after a `connected` event is the pair-only race; scan again via the server-mode method.
   Expect the SAME base LID with a new device suffix (`:94` → `:97`); the base LID not
   changing is normal and does not mean the pairing failed.
4. Kill the temp bridge to free port 3000: kill by PID from `pgrep -a node | grep bridge`.
   Never `pkill -f "bridge.js …"` from a shell whose own argv contains that string — pkill
   self-matches the ssh wrapper and kills your own session before anything else runs.
5. Greg restarts: `systemctl restart hermes-gateway-johnny` — the gateway spawns its own
   bridge with the fresh creds and re-attempts the parked platform.
6. Verify the full loop: `grep "Bridge ready" gateway-service.log`, then Greg messages
   himself; inbound must appear in gateway.log and Johnny must reply. Note the bridge.log
   path follows the session path (legacy `whatsapp/bridge.log` vs
   `platforms/whatsapp/bridge.log`), and a stale `tail -f` on the old path shows frozen
   content — check the NEW log after a restart. Bonus matcher probe: `curl
   http://127.0.0.1:3000/messages` on a temporarily-owned bridge returns exactly what the
   matcher accepted (chatId/senderId/body) — it drains the queue, only do this on a bridge
   you own.
