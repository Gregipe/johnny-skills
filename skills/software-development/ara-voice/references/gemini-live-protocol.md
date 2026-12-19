# Gemini Live API — Protocol & Client Rules

Voice-to-voice via Google's Live API. Endpoint (WebSocket, JSON text frames):

```
wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent?key=API_KEY
```

## Message flow

1. FIRST client message must be `{"setup": {...}}`. The relay injects `model`, `generationConfig.responseModalities=["AUDIO"]`, `speechConfig.voiceConfig.prebuiltVoiceConfig.voiceName` from env; the page sends only `systemInstruction` (persona) + modalities.
2. Server replies `{"setupComplete": true}` → live. Then stream mic continuously: `{"realtimeInput": {"audio": {"mimeType": "audio/pcm;rate=16000", "data": "<base64 PCM16 LE>"}}}`. The `audio` Blob field replaced the deprecated `mediaChunks`.
3. Model speech arrives as `serverContent.modelTurn.parts[].inlineData` (`audio/pcm;rate=24000`, base64), with `serverContent.turnComplete: true` at turn end.
4. `serverContent.interrupted: true` = barge-in happened → flush the client playback queue immediately.
5. `goAway` = server ended the session (show restart affordance).

## Audio specs (the mismatch that bites)

- INPUT: PCM16 little-endian @ 16 kHz, mono.
- OUTPUT: PCM16 little-endian @ 24 kHz (read the `rate=` param in the part's mimeType; default 24000).
- VAD, barge-in and end-of-turn are SERVER-side (`automaticActivityDetection`, on by default). The client just streams mic audio — no client VAD, no RMS gating (it delays activity detection).

## Client JS rules (browser)

- **Mic:** AudioContext + ScriptProcessor (or AudioWorklet). Do NOT rely on `new AudioContext({sampleRate:16000})` — iOS Safari ignores the override and delivers 48 kHz. Always downsample `e.inputBuffer` → 16 kHz with linear interpolation (`i * ratio` fractional indexing) and emit Int16.
- **Echo:** connect the mic processor to a zero-gain node before destination — keeps ScriptProcessor firing without playing the mic back. Speaker replay feeding the mic makes the model hear itself (the old ARA echo bug, new stack).
- **Playback:** queue decoded chunks; `start(t) = max(ctx.currentTime + 0.02, nextPlay)`, `nextPlay = t + duration`. On `interrupted`, `stop()` every scheduled source, clear the queue, reset `nextPlay`. Resample 24 kHz → `ctx.sampleRate` before `createBuffer` or speed is wrong. Tap the orb AnalyserNode off the playback master gain (`master.connect(analyser)`), not after `destination`.
- **State captions:** idle → connecting (before setupComplete) → listening (setupComplete) → speaking (first audio chunk) → back to listening only when the queue drains AND turnComplete was seen. Single caption line, no scroll (Greg's voice-UI spec).

## Key & model validation (before wiring anything)

- Key format is not always `AIza…` — newer keys (e.g. `AQ.Ab8…`) are valid as `?key=`. Never judge a pasted key by shape; TEST it:
  `curl "https://generativelanguage.googleapis.com/v1beta/models?key=KEY"` → HTTP 200 = valid.
- The models list is paginated (`nextPageToken`); live/native-audio models often land on page 2. Grep `"name": "models/..."` for `live|native|omni` and confirm a model ID exists on the key before hardcoding it.
- Bearer-header auth 401s on this endpoint: API keys go in `?key=`, OAuth access tokens in `?access_token=` (short-lived — never in a systemd EnvironmentFile).

## Deployment map (Hetzner VPS)

- `/opt/gemini-voice/` — relay.py, index.html, .env (chmod 600), .venv (`websockets>=14,<16`)
- systemd `gemini-voice.service` — `EnvironmentFile=/opt/gemini-voice/.env`, `LISTEN_PORT=8770`, `Restart=always`
- Caddy `:8769` — `file_server` + `handle /ws { reverse_proxy 127.0.0.1:8770 }` + `header Cache-Control "no-store"` (avoids ARA-style cache-buster games while iterating)
- Cloudflare: ingress rule `voice.move78.work → http://localhost:8769` BEFORE the 404 catch-all; DNS via `cloudflared tunnel route dns <uuid> voice.move78.work`; then `systemctl restart ara-tunnel` (5–15 s of 502s on other subdomains — expected)
- E2E test without a mic: generate speech locally (`say -o out.wav --data-format=LEI16@16000 "hello"` on macOS), strip the WAV header, base64 it into `realtimeInput.audio` frames over a Python `websockets` client to `wss://voice.move78.work/ws`, and assert an `inlineData` audio part comes back. A `clientContent` text turn ("say hello") also exercises the model→audio path.

## Security stance

Key is server-side only (relay env). The page is public — anyone with the URL burns API credits. When it graduates from demo: Caddy basicauth (same pattern as the ARA dash) or Google's ephemeral-token flow (`POST /v1beta/auth_tokens`) so the key never leaves the server.
