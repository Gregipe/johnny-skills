#!/usr/bin/env python3
"""Watch a remote WhatsApp bridge running `--pair-json`, render each fresh QR as a PNG,
pop it on the Mac screen (Preview) until the scan completes.

Run from the Mac while a bridge like this is running on the server:
  cd <bridge dir> && HERMES_WHATSAPP_BRIDGE_TOKEN=$(openssl rand -hex 16) \
    WHATSAPP_MODE=self-chat node bridge.js --pair-json --session <session> > /tmp/wa-pair.log 2>&1 &

Usage:
  python3 pair_qr_watch.py <host> <remote_log> [--ssh-user root]
      [--png-prefix ~/Desktop/wa-pair] [--timeout 280]
Exits printing PAIR END: connected | error:<line> | timeout.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time


def fetch(host, user, remote_log):
    r = subprocess.run(
        ["ssh", "-o", "ConnectTimeout=10", f"{user}@{host}", f"cat {remote_log}"],
        capture_output=True, text=True, timeout=30)
    return r.stdout if r.returncode == 0 else ""


def ensure_qrcode():
    """Return a python that can `import qrcode`, bootstrapping a scratch venv if needed."""
    try:
        import qrcode  # noqa: F401
        return sys.executable
    except ImportError:
        venv = os.path.join(tempfile.gettempdir(), "wa-qrvenv")
        py = os.path.join(venv, "bin", "python3")
        if not os.path.exists(py):
            subprocess.run([sys.executable, "-m", "venv", venv], check=True)
            subprocess.run([os.path.join(venv, "bin", "pip"), "-q", "install", "qrcode[pil]"], check=True)
        return py


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("host")
    ap.add_argument("remote_log")
    ap.add_argument("--ssh-user", default="root")
    ap.add_argument("--png-prefix", default=os.path.expanduser("~/Desktop/wa-pair"))
    ap.add_argument("--timeout", type=float, default=280)
    args = ap.parse_args()

    py = ensure_qrcode()
    render = os.path.join(tempfile.gettempdir(), "wa_render_qr.py")
    with open(render, "w") as f:
        f.write("import qrcode, sys\n"
                "img = qrcode.make(sys.argv[1], box_size=14, border=4)\n"
                "img.save(sys.argv[2])\n")

    start, last_payload, n, status = time.time(), None, 0, "timeout"
    while time.time() - start < args.timeout:
        log = fetch(args.host, args.ssh_user, args.remote_log)
        if '"event":"connected"' in log:
            status = "connected"
            break
        if '"event":"error"' in log:
            status = "error:" + [l for l in log.splitlines() if '"event":"error"' in l][-1]
            break
        qrs = [l for l in log.splitlines() if '"event":"qr"' in l]
        if qrs:
            payload = json.loads(qrs[-1])["qr"]
            if payload != last_payload:
                last_payload = payload
                n += 1
                png = f"{args.png_prefix}-{n}.png"
                subprocess.run([py, render, payload, png], check=True)
                subprocess.run(["osascript", "-e", 'quit app "Preview"'], capture_output=True)
                subprocess.run(["open", png])
                print(f"QR #{n} on screen at {time.strftime('%H:%M:%S')} — scan with phone camera", flush=True)
        time.sleep(12)
    print(f"PAIR END: {status}")


if __name__ == "__main__":
    main()
