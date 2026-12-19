# Import a server session into the local DB

When Greg wants to open/resume a VPS-hosted session (WhatsApp self-chat etc.) from the Mac TUI
(`/sessions <id>`, `/resume <id>`, or a clickable local `@session:` link). Proven working.

## Procedure

1. **Back up the local DB first** — WAL-consistent even while a gateway holds it open:
   `sqlite3 ~/.hermes/profiles/johnny/state.db ".backup ~/.hermes/profiles/johnny/state.db.bak-$(date +%Y%m%d)"`
2. **Dump the server session to a local JSON file** via ssh sqlite (session row + all messages ordered by id).
   Pitfall: messages carry BLOB columns (`display_identity`, sometimes `reasoning_content` etc.) — plain
   `json.dumps` dies with "Object of type bytes is not JSON serializable". Use a custom encoder that wraps
   bytes as `{"__b64__": "..."}` and decode on import.
3. **Import with local sqlite3 stdlib** (no Hermes imports needed):
   - Map columns BY NAME both ways — the local schema is a superset of the server's; insert only columns that exist locally.
   - Messages: OMIT `id` — it's an INTEGER PRIMARY KEY and server ids collide with existing local rows. Insert in ascending old-id order; auto-assigned ids preserve order.
   - NULL the dangling id-reference columns (`absorbed_message_uids`, `tool_call_uids`, `tool_call_uid`) — the old numeric ids now point at unrelated local rows. Keep `message_uid` (uuid; no unique index on it in practice).
   - Copy `runtime_revision` / `runtime_generation` / `transcript_revision` from a recent local session so no message migration triggers on read.
   - Sessions row: recompute `message_count`/`tool_call_count` from the actual rows (server's stored counts are stale); set `ended_at` = last message timestamp and `end_reason` = 'imported_snapshot' (closed snapshot — the server copy stays live and keeps growing); set a descriptive `title` (server auto-titles are stale garbage); `system_prompt` may stay NULL — resume rebuilds it.
   - `BEGIN IMMEDIATE` + a busy_timeout — the gateway may hold the DB in WAL.
4. **Verify with Hermes's own resume path, not just raw SQL**: write a tiny scratch module and run
   `HERMES_HOME=<profile home> hermes --run-module scratch_verify` that calls
   `SessionDB(db_path, read_only=True).get_resume_conversations(sid)` and prints counts. The bare
   tools python lacks runtime deps (`ruamel` missing); `hermes --run-module` runs inside the real
   runtime env. Delete the scratch module afterwards.
5. **Check rollback** — a `.backup` restore via `sqlite3 ... ".restore"` if the import goes wrong.

## What Greg sees on resume (set expectations up front)

- `model_history` = only `active=1` rows. Long-lived gateway sessions have most rows `active=0`
  (compaction/eviction) — the import preserves flags, so local resume = server resume exactly.
- `display_history` = `active=1 OR compacted=1` rows — the full scrollable transcript.
- So: the model context resumes from the live tail; older topics (e.g. a specific planning discussion
  buried mid-session) are in the scrollable history and can be pulled into context on request.
- `session_search`'s reported `message_count` is the ACTIVE-row count, not total rows — don't conclude
  the import is truncated from that number; check with SQL.

## Pitfalls

- Imported transcripts contain raw tool-call payloads — API keys and credentials appear verbatim in
  `tool_calls` JSON. Flag any secrets you see to Greg for rotation; a live key sitting in history is a leak.
- It's a snapshot, not a mirror: new server messages never appear locally, and local continuation
  stays local. State this before Greg resumes so he picks the right host for "continue".
- `/sessions` bare lists only the ~10 most recent by activity — an old imported session won't show;
  hand Greg `/sessions <id>` / `/resume <id>` instead of telling him to browse.
