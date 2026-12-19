#!/usr/bin/env python3
"""Gemini Live relay — browser WebSocket <-> Google BidiGenerateContent WebSocket.

Passthrough with two jobs:
  * inject model / voice / audio modality into the client's setup message (env-driven)
  * keep the GEMINI_API_KEY server-side

Logs go to stdout (journald via systemd). Deployed at /opt/gemini-voice/relay.py.
"""
import asyncio
import json
import logging
import os

import websockets

GOOGLE_WS = (
    "wss://generativelanguage.googleapis.com/ws/"
    "google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent"
)

API_KEY = os.environ["GEMINI_API_KEY"]
MODEL = os.environ.get("GEMINI_LIVE_MODEL", "models/gemini-2.5-flash-native-audio-latest")
VOICE = os.environ.get("GEMINI_VOICE_NAME", "Puck")
HOST = os.environ.get("LISTEN_HOST", "127.0.0.1")
PORT = int(os.environ.get("LISTEN_PORT", "8770"))

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("gemini-relay")


def prepare_setup(raw: dict) -> dict:
    """Force model/voice/audio-out from env; everything else passes through."""
    setup = raw.setdefault("setup", {})
    setup["model"] = MODEL
    gc = setup.setdefault("generationConfig", {})
    gc["responseModalities"] = ["AUDIO"]
    voice_cfg = setup.setdefault("speechConfig", {}).setdefault("voiceConfig", {})
    voice_cfg.setdefault("prebuiltVoiceConfig", {})["voiceName"] = VOICE
    return raw


async def google_to_browser(google_ws, browser_ws) -> int:
    n = 0
    async for message in google_ws:
        await browser_ws.send(message)
        n += 1
    return n


async def handle_client(browser_ws):
    peer = browser_ws.remote_address
    log.info("client connected: %s", peer)
    sent = received = 0
    try:
        async with websockets.connect(f"{GOOGLE_WS}?key={API_KEY}") as google_ws:
            log.info("google session open for %s (model=%s, voice=%s)", peer, MODEL, VOICE)
            to_browser = asyncio.create_task(google_to_browser(google_ws, browser_ws))
            try:
                async for message in browser_ws:
                    try:
                        msg = json.loads(message)
                    except (json.JSONDecodeError, TypeError):
                        await google_ws.send(message)  # opaque passthrough
                    else:
                        if sent == 0 and "setup" in msg:
                            msg = prepare_setup(msg)
                        elif sent == 0:
                            log.warning("first client message was not setup: %s", peer)
                        message = json.dumps(msg)
                        await google_ws.send(message)
                    sent += 1
                    if sent % 200 == 0:
                        log.info(
                            "%s: %d client msgs forwarded, %d model msgs back",
                            peer, sent, received,
                        )
            except websockets.exceptions.ConnectionClosed:
                pass
            finally:
                to_browser.cancel()
                try:
                    received = await to_browser
                except (asyncio.CancelledError, websockets.exceptions.ConnectionClosed):
                    pass
    except Exception as exc:
        status_code = getattr(exc, "status_code", None)
        if status_code:
            log.error("google rejected session for %s: HTTP %s", peer, status_code)
        else:
            log.exception("session error for %s", peer)
    log.info("client disconnected: %s (sent=%d, received=%d)", peer, sent, received)


async def main():
    log.info("starting relay on %s:%s", HOST, PORT)
    async with websockets.serve(handle_client, HOST, PORT):
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
