---
name: ara-voice
description: ARA voice capabilities — async voice notes via Baileys and real-time voice calling via WhatsApp Calling API. Covers Whisper transcription, coaching-thread routing, Pipecat architecture, STT→LLM→TTS cascade, and voice confirmation patterns.
---

# ARA Voice Capabilities

This skill covers all voice-related functionality in ARA — both async voice notes (transcribed and processed through the coaching thread) and real-time voice calls (live WebRTC conversations).

## Voice Modes

| Mode | Transport | Use Case | Documentation |
|------|-----------|----------|---------------|
| **Async Voice Notes** | Baileys sidecar + HTTP | Record → send → transcribe → respond | See "Voice Note Pipeline" below |
| **Real-Time Voice Calls** | WhatsApp Calling API + Pipecat | Live bidirectional conversation | See "Voice Calling" below |
| **Gemini Live Speech-to-Speech** | Browser WS → relay → Gemini Live API | Native audio-in/audio-out, no STT/LLM/TTS cascade | See "Gemini Live (Speech-to-Speech)" below |

## Voice Note Pipeline

> **For async voice notes (record → send → transcribe → respond), see `ara-voice-pipeline`.** This skill absorbs that content for discoverability.

Voice notes are treated as **just another message format** — transcribed and fed into the coaching thread identically to text messages.

### Architecture

```
Voice note (WhatsApp self-chat)
  → Sidecar sendAudioToARA() → POST /api/whatsapp/voice-inbound
  → Scribe v2 transcription (ElevenLabs) with speaker diarization
  → Fallback: Whisper small.en
  → ROUTING:
      ├─ Transcript contains "eval"/"evaluate"? → EVAL PIPELINE
      ├─ Duration > 90s, no keyword? → AMBIGUITY ASK
      └─ Default → COACHING PIPELINE
```

### Key Design Decisions

1. **Single coaching thread** — Both text and voice go through the same thread for context awareness
2. **No field-agent wrapper** — Just `🎤 {transcript}`, plain text with source prefix
3. **No separate confirmation flow** — Voice notes use the same `[ACTION: ASK/NOW]` gates as text
4. **Contact detail guard** — Email/phone/name from voice notes require explicit confirmation due to STT garble risk

### Voice Confirmation Patterns

When voice notes propose data-modifying actions:

- **Layer 1:** System prompt rule — show values and ask before executing
- **Layer 2:** Code guard — `voice_note` flag forces `[ACTION: ASK]`
- **Layer 3:** `pre_confirmed` flag — bypasses gate when user explicitly confirms

See `references/voice-confirmation-debugging-june14-2026.md` for full implementation.

## Voice Calling

> **For real-time voice calls (live WebRTC via WhatsApp Calling API), see `ara-voice-calling`.** This skill absorbs that content for discoverability.

Real-time voice uses Pipecat with:
- **STT:** ElevenLabs Scribe v2 Realtime (or Deepgram streaming)
- **LLM:** DeepSeek V4 Pro (default) or configurable
- **TTS:** ElevenLabs (streaming)
- **Transport:** SmallWebRTSTransport or WhatsApp Calling API

### Architecture

```
User's phone (WhatsApp call)
  → Meta Cloud API (WhatsApp Calling)
  → Pipecat pipeline:
       STT → LLM → TTS
  → User hears response
```

### Voice Confirmation in Calls

- **Dual confirm safety:** Proposes actions, asks for verbal confirmation before executing
- **Batch confirmation:** Stage all actions silently, present as batch, confirm with one "confirm"
- **Immediate notification:** After confirmation, sends WhatsApp summary to owner

### Pipecat Patterns

See `references/narrationgate-bridge-patterns-july2026.md` for:
- NarrationGate — suppress LLM thinking/narration from TTS
- TTSSanitizer — strip markdown before TTS
- FrameProcessor passthrough requirements

## Gemini Live (Speech-to-Speech)

Native audio-in/audio-out (single model, no STT/LLM/TTS cascade) — preferred for NEW browser voice work. Lower latency than the Pipecat cascade.

- **Architecture:** browser orb page ↔ `wss://voice.move78.work/ws` (Cloudflare tunnel) ↔ `/opt/gemini-voice/relay.py` (127.0.0.1:8770, systemd `gemini-voice`, venv `.venv`) ↔ Google `BidiGenerateContent` WS. API key lives ONLY in `/opt/gemini-voice/.env` — never in the page.
- **Serving:** Caddy `:8769` = `file_server` (root `/opt/gemini-voice`, `Cache-Control no-store` so page edits reach the browser) + `reverse_proxy /ws → 127.0.0.1:8770`. Tunnel ingress `voice.move78.work → localhost:8769`; DNS via `cloudflared tunnel route dns <tunnel-uuid> voice.move78.work`. Relay binds 127.0.0.1 → no ufw change.
- **Model:** `models/gemini-2.5-flash-native-audio-latest` (GA); `gemini-3.8-live` / `gemini-4-live` also on Greg's key. Swap via `GEMINI_LIVE_MODEL` in `.env`; voice via `GEMINI_VOICE_NAME` (e.g. `Puck`).
- **Client audio non-negotiables** (full protocol + rules: `references/gemini-live-protocol.md`): downsample mic to 16 kHz PCM16 in JS — `AudioContext` sampleRate override is ignored by iOS Safari; model output is 24 kHz — resample to the playback context rate or speech is chipmunk/slow; never route mic back to speakers (zero-gain node) — the model hears itself. Server-side VAD + barge-in: client streams mic continuously, no client VAD.
- **Files:** known-good relay `templates/gemini-live-relay.py` (deployed `/opt/gemini-voice/relay.py`); working orb page `/opt/gemini-voice/index.html` (local staging `~/Projects/gemini-voice/`).

## Common Patterns

### Voice-Text Parity

Voice and text should behave identically:
- Same confirmation gates
- Same thread context
- Same tool execution
- Same fallback logic

### STT Provider Selection

| Provider | Use Case | Cost |
|----------|----------|------|
| ElevenLabs Scribe v2 | Primary, best accuracy | Pay per second |
| Whisper (local) | Fallback when API fails | Free (compute) |
| Deepgram Streaming | Real-time calls | Pay per second |

### Error Handling

Every exit path must produce user-facing output:
- Empty transcript → "Sorry, I could not understand the audio..."
- 5xx error → "Sorry, I ran into an error processing that..."
- Timeout → "Could you send a text message instead?"

## References

### From ara-voice-pipeline
- `references/scribe-v2-integration.md` — Scribe v2 STT setup
- `references/voice-confirmation-debugging-june14-2026.md` — Full confirmation trace
- `references/voice-routing-design-june25.md` — Routing logic
- `references/tts-sanitizer-july2026.md` — Markdown stripping

### From ara-voice-calling
- `references/ara-voice-phase1-tool-calling.md` — Tool calling in voice
- `references/voice-confirm-audit-design.md` — Confirmation UX
- `references/vad-mandatory-for-stt.md` — VAD requirements
- `references/elevenlabs-tts-auth-issue.md` — Auth troubleshooting

## Gemini Live Stack (voice.move78.work, Dec 2026)

Browser-native speech-to-speech demo replacing the STT→LLM→TTS cascade. Deployed on the Hetzner VPS:

- **Page:** `index.html` (single file, orb UI) served by Caddy `:8769` (`basicauth` greg + `file_server` + `handle /ws { reverse_proxy 127.0.0.1:8770 }`), public via Cloudflare tunnel `voice.move78.work`. Basic auth works for the WS too with NO page changes: browsers send cached same-origin HTTP basic-auth credentials on WebSocket upgrades — hash via `caddy hash-password --plaintext '…'`, verify WS with `additional_headers={"Authorization": "Basic …"}`.
- **Relay:** `/opt/gemini-voice/relay.py`, systemd `gemini-voice`, binds 127.0.0.1:8770, forwards browser WS ↔ Google `BidiGenerateContent`; API key in `/opt/gemini-voice/.env` (chmod 600)
- Local staging copies: `~/Projects/gemini-voice/` (Mac), scratch venv in profile cache

### Live API protocol facts (learned the hard way)

- **JSON mode has NO `speechConfig` field** — Google closes with 1007 `Unknown name "speechConfig"`. The relay must NOT inject it; native-audio models use their default voice.
- `responseModalities: ["AUDIO"]` only — `["AUDIO","TEXT"]` is rejected on native-audio models (1007).
- **Input PCM16 @ 16kHz, output PCM16 @ 24kHz** — different rates; resample both directions (client downsamples mic to 16k, upsamples model audio to the playback context rate).
- **Stream continuously** — after speech, keep sending silence frames; stopping the stream leaves the turn hanging with no response. Server-side VAD (automatic activity detection) is on by default; barge-in comes back as `serverContent.interrupted` → flush playback queue.
- First client message MUST be the setup message.
- Works as `?key=<KEY>`; the `AQ.Ab8...`-format keys are valid Gemini API keys.
- Models verified working on Greg's key: `models/gemini-2.5-flash-native-audio-latest` (GA), `models/gemini-3.1-flash-live-preview`, `models/gemini-3.8-live` (most audio output).

### Voice selection (verified Dec 2026)

- **Field placement:** `generationConfig.speechConfig.voiceConfig.prebuiltVoiceConfig.voiceName`. Top-level `setup.speechConfig` and `setup.voiceConfig` are BOTH rejected with 1007 — `speechConfig` must nest inside `generationConfig`.
- **Model matters:** `gemini-2.5-flash-native-audio-latest` accepts ONLY the 8 global voices (Aoede, Charon, Fenrir, Kore, Leda, Orus, Puck, Zephyr) and rejects every regional name. `gemini-3.8-live` accepts all 22 — the regional rollout (Nov 2026, 66 voices in the consumer app) DID reach the API. Use 3.8-live for Indian/regional voices.
- **Voice catalog (gemini-3.8-live):** Global: Puck, Aoede, Kore, Leda, Charon, Fenrir, Orus, Zephyr. UK English: Sage, Vale, River, Luna. India: Diya, Arjun, Priya, Aarav, Ananya, Meera, Rohan, Kabir, Ishaan, Tara. Unknown names close with 1007 ("not available for model"), so validity is probe-testable. No official per-voice gender/locale mapping is published — let the user listen.
- **Pricing:** gemini-3.8-live bills per minute: audio in $0.005/min, audio out $0.018/min (or token rates $3/$12 per 1M) — same ballpark as native-audio for conversations. Native-audio bills tokens only ($3 in / $12 out per 1M, ≈32ms/token).
- **Accent is driven by `languageCode`, NOT the voice name** — an India voice with no pin speaks American English. Pin `en-IN` (India group) / `en-GB` (UK group) inside `speechConfig` for real regional accents. It's a soft preference, not a lock: Hindi input under `en-IN` still comes out native Hindi. Ceiling is ~7-8/10 "Indian" by accent-classification (Google's regional voices are deliberately natural, not exaggerated); prompts don't push it further. Verify accents by feeding generated audio to a text model (transcribe + accent-judge) — you can't hear it yourself.
- **Relay protocol:** browser sends `setup.voiceName` (custom field) → relay whitelists against the catalog and injects the speechConfig block; strips the field so it never reaches Google. `.env GEMINI_VOICE_NAME` is the fallback when absent.
- **Preview samples:** cached WAVs at `/opt/gemini-voice/voices/<Name>.wav` (24 kHz PCM16, ~4–8 s each, generated once via a text `clientContent` turn). REGENERATE previews when switching models — the same voice name can sound different on a different model. The page dropdown plays these — no API cost per preview.
- **Page UX:** voice pill top-right → panel grouped Global / UK English / India (scrollable, `max-height:min(600px,100dvh-140px)`), play + select + check per row, `localStorage['gv-voice']` persists; selection applies on the NEXT session (voice is fixed at session setup).

### Testing recipe (E2E)

1. Text-turn probe: setup → `clientContent` text turn → expect `setupComplete` + audio `inlineData` parts.
2. Speech probe: use REAL human speech — macOS `say` output fails STT (empty turn). Google's sample works: `https://storage.googleapis.com/cloud-samples-tests/speech/brooklyn.flac` (ffmpeg → 16k mono WAV). Send chunks in real time + 8s trailing silence.
3. Browser: headless `getUserMedia` may hang forever (neither resolve nor reject) — page must race a 12s timeout. Verify public path with a raw `new WebSocket('wss://voice.move78.work/ws')` probe.

### Pitfalls

- **Google can deliver Live API WS frames as BINARY.** Python's `json.loads` accepts bytes, so server-side tests pass while browser `JSON.parse(Blob)` throws and the page hangs on "Connecting…". The relay MUST decode `bytes` → `str` before forwarding to the browser, and the page should set `ws.binaryType='arraybuffer'` + decode defensively. Verified fix (Dec 2026): relay decodes, page tolerant — always assert the browser-visible frame type with a real browser probe, not a Python client.
- Empty `turnComplete` with no parts = STT miss; frontend must drop back to listening, not hang on "speaking".
- Relay log counter bug pattern: reading a task's result AFTER cancelling it always yields the default — read `task.result()` first if `task.done()`, else cancel.
- When rewriting `/root/.cloudflared/config.yml`, the catch-all `- service: http_status:404` line must keep its dash and sit at ingress top level, not nested under a hostname.

## Pitfalls

### Voice Prefix Detection
Voice notes enter with `🎤` prefix. Question detection must strip this before checking:
```python
_msg_clean = user_msg.lstrip('🎤').strip()
```

### data_modifying_tools Sync
Every new mutation tool MUST be added to `data_modifying_tools` set or voice gate won't fire.

### Pre-Confirmed Order
`pre_confirmed` check MUST run BEFORE `voice_note` check — voice notes always win.

### Interim Messaging
Send "Processing..." BEFORE audio transcription starts — user needs feedback during 10-25s latency.

### NarrationGate Required
Without it, LLM thinking ("Let me check that...") leaks into TTS and is read aloud to user.
