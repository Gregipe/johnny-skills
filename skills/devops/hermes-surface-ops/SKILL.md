---
name: hermes-surface-ops
description: "Start/stop Hermes dashboard, webapp, or local gateway."
version: 1.0.0
author: Johnny (Chief of Staff)
license: MIT
platforms: [macos, linux]
metadata:
  hermes:
    tags: [hermes, dashboard, webapp, gateway, local-web]
    related_skills: [johnny-dashboard, hermes-config-inspection, infrastructure]
---

# Hermes Surface Ops

## When to Use

- Greg asks to start, stop, or check the Hermes dashboard, webapp, or a local gateway.
- Confusion between `hermes dashboard`, `hermes webapp`, and `hermes serve`.
- A gateway launch refuses to start and the reason is unclear.

Operating Hermes's OWN serving surfaces on the Mac: the web dashboard, the
Desktop-in-browser webapp, and the local gateway. Disambiguate first: Greg's
personal CoS app is the johnny-dashboard skill (8410/8411); "the Hermes
dashboard" means THIS one.

## Surface map

| Command | What it is | Port | Prerequisites |
|---|---|---|---|
| `hermes dashboard` | Web UI dashboard — config, keys, skills, MCP, sessions; embeds the real TUI | 9119 | none (builds web/dist if missing) |
| `hermes webapp` | Hermes Desktop workspace in a browser | 9120 | webapp.enabled:true in the DEFAULT profile's config + a running gateway for the default home |
| `hermes serve` | Headless backend the desktop app spawns (no SPA) | — | desktop app |

There is no `hermes web` command — the CLI suggests webapp/webhook.

## Start the dashboard

1. `hermes dashboard --status` first.
2. Launch persistent: terminal(background=true, persist_on_release=true) →
   `cd ~/.hermes/hermes-agent && exec hermes dashboard`. First run builds the
   web UI before serving; poll `lsof -nP -iTCP:9119 -sTCP:LISTEN` until it
   listens (it binds within seconds once built).
3. It auto-opens Greg's browser; verify independently with browser_exec:
   title "Hermes Agent - Dashboard", sidebar CHAT/SESSIONS/FILES/MODELS/LOGS/
   CRON/SKILLS/PLUGINS/MCP/CHANNELS, URL carries `?profile=<active>`.
4. Unified by default: a launch from a named profile attaches to (or starts)
   ONE machine-level server and preselects that profile. `--isolated` runs a
   dedicated profile-scoped server instead.
5. Loopback bind needs no auth; a public bind always requires password/OAuth
   (`--insecure` is a deprecated no-op). Stop everything with
   `hermes dashboard --stop`.

## Webapp gotchas

- `hermes webapp --status` names the exact config file it reads — the DEFAULT
  profile's (~/.hermes/config.yaml), even when run from a profile-scoped shell.
  `hermes config set webapp.enabled true` from such a shell writes the ACTIVE
  profile's config instead (see hermes-config-inspection); prefix
  `HERMES_HOME=~/.hermes` to hit the right file and revert any stray profile
  write.
- The webapp also needs a gateway for the default home. A vague launch refusal
  ("The gateway did not start (draining).") hides the real cause — read
  `HERMES_HOME=~/.hermes hermes gateway status`, which prints
  "already in use by the '<profile>' profile gateway" when another gateway owns
  the shared bot tokens. Hermes's recommended fix is
  `hermes gateway migrate --multiplex` (one gateway serves every profile).
  Never strip tokens or stop the owning gateway to force the start — that drops
  Greg's messaging. Migration is approval-gated: propose it, get Greg's
  go-ahead, do not run it as background ops.
- webapp.enabled:true with no default gateway is dormant, not broken — it
  activates when the gateway question is resolved.

## Gateway ownership check

`HERMES_HOME=~/.hermes hermes gateway status` (from any shell) lists every
running gateway AND every shared-token conflict across profiles. Greg's
profiles are clones, so several hold the same TELEGRAM_BOT_TOKEN/
DISCORD_BOT_TOKEN — exactly one gateway may own each token, and the status
output says who. Check it before starting any second gateway. WhatsApp lives
on the Hetzner VPS gateway; the Mac gateway owns Telegram/Discord.
