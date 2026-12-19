#!/usr/bin/env python3
"""Two-host dashboard task parity: server wins on shared ids, keep local-only.

Usage:
  mkdir -p /tmp/johnny_sync
  ssh root@46.224.132.99 'cat /root/johnny-dashboard/data.json' > /tmp/johnny_sync/server_data.json
  python3 scripts/task_sync.py
  scp /tmp/johnny_sync/new_server.json root@46.224.132.99:/root/johnny-dashboard/data.json.tmp
  ssh root@46.224.132.99 'mv /root/johnny-dashboard/data.json.tmp /root/johnny-dashboard/data.json'
Then re-read BOTH data.json files: task count and tasks_due_today must match the printed values.
"""
import json
import os

LOCAL = os.path.expanduser("~/Projects/johnny-dashboard/data.json")
SERVER = "/tmp/johnny_sync/server_data.json"   # fetched via ssh cat
OUT = "/tmp/johnny_sync/new_server.json"        # staged for scp + mv on the server

_DONE = {"done", "completed", "cancelled", "closed"}


def due_today(tasks):
    return sum(
        1 for t in tasks
        if t.get("group") == "today"
        and str(t.get("status", "open")).lower() not in _DONE
    )


def load(p):
    with open(p) as f:
        return json.load(f)


def atomic_write(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)


def main():
    local = load(LOCAL)
    server = load(SERVER)
    lt, st = local.get("tasks", []), server.get("tasks", [])
    server_ids = {t["id"] for t in st}
    local_only = [t for t in lt if t["id"] not in server_ids]
    merged = st + local_only  # server order; server wins on shared ids

    local["tasks"] = merged
    local["briefing"]["stats"]["tasks_due_today"] = due_today(merged)
    atomic_write(LOCAL, local)

    server["tasks"] = merged
    server["briefing"]["stats"]["tasks_due_today"] = due_today(merged)
    atomic_write(OUT, server)

    print(f"local {len(lt)} + server {len(st)} -> merged {len(merged)}")
    print("local-only kept:", [t["id"] for t in local_only])
    print("tasks_due_today (both):", due_today(merged))
    print("local written:", LOCAL)
    print("server file staged:", OUT, "(scp to data.json.tmp, then mv)")


if __name__ == "__main__":
    main()
