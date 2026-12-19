---
name: session-recall
description: "Use when Greg asks to find or reopen past conversations."
version: 1.0.0
author: Johnny
license: MIT
metadata:
  hermes:
    tags: [session-search, recall, history, cross-host]
    category: productivity
---

# Session Recall

## When to Use

Greg asks "find the session where we discussed X", wants to reopen a past conversation, or asks how to load a session he saw referenced.

## The tool

`session_search` is BUILT IN — no plugin, no skill, nothing to enable. The answer to "what do we need to install?" is "nothing"; prove it with a live query.
- Discovery: `query` → top-N matching sessions (top result fully hydrated; lower-ranked give the anchor message). `sort:"newest"` for "where did we leave X"; relevance-only for exploratory recall.
- Scroll: `session_id` + `around_message_id` (window N) zooms into one spot.
- Read whole: `session_id` alone. `profile` reads another LOCAL profile read-only.
- Browse: no args = recent sessions.
- Results carry `link` values (`@session:<profile>/<id>`). Write the link VERBATIM, inline mid-sentence — it renders as a clickable titled link in the TUI; markdown links, backticks, or putting it on its own line break the rendering.
- Fire two or three queries with different phrasings in parallel (e.g. "family financial planning funds" AND "mutual funds allocation") — a single phrasing misses sessions that discuss the topic in different vocabulary.

## Cross-host reality — the #1 miss

The johnny profile runs on TWO hosts with SEPARATE history databases:
- Mac (this TUI): `~/.hermes/profiles/johnny/state.db` — all local session_search sees.
- VPS (46.224.132.99 gateway, WhatsApp self-chat): `/root/.hermes/profiles/johnny/state.db` — invisible to local session_search.

WhatsApp/gateway conversations live ONLY on the VPS. A local search miss proves nothing — query the server DB before ever concluding "not found". Conversely, a server session cannot be linked from the Mac TUI: `@session:` links resolve locally only.

## Querying the server DB

```
ssh root@46.224.132.99 'python3 - <<EOF
import sqlite3
db = sqlite3.connect("file:/root/.hermes/profiles/johnny/state.db?mode=ro", uri=True)
...
EOF'
```

- messages table columns: `session_id, id, role, content, timestamp` — the column is `timestamp` (unix epoch), NOT `ts`.
- Topic search inside one long session: `WHERE session_id=? AND content LIKE "%phrase%"` — long-lived gateway sessions pack many topics; a topic is a message-id RANGE, not a whole session.
- The sessions table carries platform/identity info (`platform='whatsapp'` = the self-chat session).

## Trail-following when the original is remote

A later local session that worked FROM the remote conversation embeds the trail in its own history: the remote session_id and exact message ids sit in tool_call arguments (sqlite reads pinned to a sid + id list). Search local history first for the session that consumed the original — its bookend text often names the deliverable — then reuse those ids against the server DB. That beats a blind LIKE sweep and lands you on the exact message range.

## Reopening / handing a session to Greg

- Local session: hand Greg the `link`.
- Server session, two options:
  - **Reopen ON the server** — `/root/.local/bin/hermes -p johnny --resume <session_id> --tui` (the server binary is off the non-interactive ssh PATH). The only way to CONTINUE the live session.
  - **Import into the local DB** so it opens from this Mac's TUI (`/sessions <id>` or `/resume <id>` — old sessions won't be in the top-10 recency list, hand Greg the command) and gets a working local link. Full recipe + pitfalls: references/import-server-session-locally.md. It is a snapshot: local continuation forks and never syncs back; imported history contains raw tool-call payloads — flag any API keys you see for rotation.
- For quick local reading without import, export the wanted message range via ssh sqlite into a Markdown/JSON file on the Mac.
- Pointers to conversations Greg re-asks about: references/session-index.md.
