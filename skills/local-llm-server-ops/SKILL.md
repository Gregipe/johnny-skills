---
name: local-llm-server-ops
description: Slow local LLM? Tune, benchmark, debug llama.cpp servers.
version: 1.0.0
author: Johnny (Chief of Staff)
platforms: [macos]
triggers:
  - local model is slow
  - make llama-server faster
  - tune local llm
  - benchmark local model
  - qwen4 slow
---

# Local LLM Server Ops

Operating, tuning, and speed-diagnosing local llama.cpp servers that back Hermes profiles.
Reference stack on Greg's machine: Qwen4-35B-A3B (UD-IQ4-XS, ~19GB) via `llama-server` on
127.0.0.1:8080, launched by `~/.local/bin/qwen4-serve`.

## Diagnose first — never tune blind

1. **Running flags:** `ps aux | grep llama-server` — record slot count (`-np`), context (`-c`),
   flash attention (`-fa`), KV cache types (`-ctk`/`-ctv`). Read the LIVE process, not the
   script — server defaults differ from hand-written flags and builds change.
2. **Residency (the key signal):** the server process RSS. A big model with small RSS (~1GB)
   means the OS is mmap-streaming it from SSD under memory pressure — that IS the slowness.
   RSS ≈ model size + KV cache = fully resident = fast. Compare RSS before/after any change.
3. **Whole-machine memory before blaming the model:** `sysctl vm.swapusage` (swap),
   `top -l 1 -n 0 | grep PhysMem` (wired/compressor/unused), `memory_pressure | tail -1`.
   Other apps eating RAM evict model pages — the model slows with no config change at all.
4. **Server state:** `curl -s http://127.0.0.1:8080/slots` → `n_ctx`, `n_prompt_tokens`.
   The TUI status-bar context % is this same ratio (tokens used ÷ the `-c` window). Near 100%
   Hermes auto-compresses history; a fat context means slower prefill and more KV memory.
   A slow reply late in a long conversation is usually context size, not the model.

## Benchmark protocol — three measurements, never one

- A small probe is overhead-dominated; never conclude speed from it.
- **Cold prefill:** ~9K-token prompt → wall time → prefill tok/s.
- **Cached repeat:** send the identical prompt twice. The second response's
  `usage.prompt_tokens_details.cached_tokens` should ≈ `prompt_tokens`, and wall time should
  drop ~an order of magnitude (observed 17.4s → 0.47s). Most conversation turns are cache
  hits — this is the dominant real-world speed factor, so always measure it.
- **Pure decode:** short prompt + `max_tokens: 800` → steady-state tok/s.
- Build payloads with `python3 -c` writing a scratch JSON file, then `curl --data @file`.
  Avoid heredoc python for HTTP probes (interactive approval can stall them mid-task) and
  nested-quote `eval` (fragile). Exact commands: `references/benchmarking.md`.

## Tuning rules for unified-memory Macs

- **Single user → `--parallel 1`.** Servers default to multiple slots; each slot multiplies
  the KV allocation and rotates the prefix cache across slots, so consecutive turns miss the
  cache and re-prefill the whole context.
- **`-fa on` + `-ctk q8_0 -ctv q8_0`** — KV quantization requires flash attention; together
  they cut KV memory ~8× vs f16 multi-slot, near-lossless quality.
- **`-b 4096 -ub 1024`** for prefill throughput.
- **Keep `-c` big enough for long sessions** (e.g. 65536): it drives both the KV ceiling and
  the TUI context gauge. Don't shrink it to save RAM without checking session needs.
- Verify every flag against `llama-server --help` before writing it into a script — builds
  differ in defaults and allowed values.

## Restart discipline

- **Never restart the model server from an agent session that depends on it** — the agent's
  own next API call goes to that server; a failed restart kills the live session. Have Greg
  restart from his own terminal, then verify.
- After restart, verify: new flags visible in `ps`, RSS back to resident level, then re-run
  the benchmark protocol and report before/after numbers.
- Record WHY each flag is set in the serve script's comments — the script is the durable
  artifact, not the chat.

## Pitfalls

- Low RSS on a big model is not "fine, it works" — it's streaming from SSD; treat it as the
  first thing to fix.
- A 9K-token cold prefill can exceed short curl timeouts — use `--max-time 180`+ or the
  probe dies before the model starts.
- Bench numbers taken while the machine is swapping are not comparable to clean runs — note
  memory state alongside results.
- `cached_tokens ≈ 0` on a repeat request means a prefix-cache miss: slot rotation, changed
  context, or a server restart since the first call.
