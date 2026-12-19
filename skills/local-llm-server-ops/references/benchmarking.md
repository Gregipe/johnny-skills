# Benchmarking & Tuning Reference

Concrete recipe for measuring and tuning a local llama.cpp server. Adapt to the machine
under test; define the server URL once and reuse it:

```bash
SERVER=http://127.0.0.1:8080
SCRATCH="${TMPDIR:-/tmp}"
```

## 1. Memory & state checks (macOS)

```bash
# Live flags + residency of the server process
ps aux | grep llama-server | grep -v grep \
  | awk '{print "CPU%:", $3, "MEM%:", $4, "RSS:", $6/1024/1024 " GB"}'

# System memory state — note it alongside any benchmark result
sysctl vm.swapusage
top -l 1 -n 0 | grep PhysMem
memory_pressure | tail -1

# Slot state: context window and current usage.
# n_prompt_tokens / n_ctx = the TUI status-bar context %.
# Save responses to files rather than piping into an interpreter.
curl -s --max-time 30 "$SERVER/slots" -o "$SCRATCH/slots.json"
python3 -c "import json; s=json.load(open('$SCRATCH/slots.json')); s=s[0] if isinstance(s,list) else s; print('n_ctx:', s['n_ctx'], 'used:', s.get('n_prompt_tokens'))"
```

Residency reading: RSS ≈ model size + KV → resident (good). RSS ≪ model size → mmap
streaming from SSD under pressure (the slowness). A ~1GB RSS on a 19GB model is the
streaming signature.

## 2. Build benchmark payloads (avoid heredocs and nested-quote eval)

Write JSON with a single-quoted `python3 -c`, then post the file:

```bash
# ~9K-token prompt: repeated filler (English ≈ 1.3 tokens/word); tune length to target
python3 -c "
import json
para = 'The quick brown fox jumps over the lazy dog. ' * 200
para = (para * 30)[:40000]
json.dump({'model': 'qwen4-35b-a3b', 'max_tokens': 50,
           'messages': [{'role': 'user', 'content': para}],
           'stream': False}, open('$SCRATCH/bench_prefill.json', 'w'))

# Pure decode payload: tiny prompt, long generation
json.dump({'model': 'qwen4-35b-a3b', 'max_tokens': 800,
           'messages': [{'role': 'user', 'content': 'Write a long essay about bridges.'}],
           'stream': False}, open('$SCRATCH/bench_decode.json', 'w'))
"
```

## 3. The three measurements

```bash
# (a) Cold prefill — generous timeout; a 9K-token prefill can take 15s+
time curl -s --max-time 180 "$SERVER/v1/chat/completions" \
  -H 'Content-Type: application/json' -d @"$SCRATCH/bench_prefill.json" \
  -o "$SCRATCH/resp_prefill.json"
python3 -c "import json; u=json.load(open('$SCRATCH/resp_prefill.json'))['usage']; print('prompt tokens:', u['prompt_tokens'], 'cached:', u.get('prompt_tokens_details', {}).get('cached_tokens'))"

# (b) Cached repeat — SAME payload file, run again immediately.
# Expect cached_tokens ≈ prompt_tokens and wall time dropping ~10-40x.
# This measurement governs conversational speed — never skip it.

# (c) Pure decode — steady-state tokens/sec
time curl -s --max-time 300 "$SERVER/v1/chat/completions" \
  -H 'Content-Type: application/json' -d @"$SCRATCH/bench_decode.json" \
  -o "$SCRATCH/resp_decode.json"
python3 -c "import json; print('completion tokens:', json.load(open('$SCRATCH/resp_decode.json'))['usage']['completion_tokens'])"
# tok/s = completion_tokens / wall_seconds from `time`
```

Sanity anchors (M5-class hardware, 3B-active MoE Q4): decode ~30 tok/s healthy; cold
prefill of 9K tokens ~15-20s (~500 tok/s); cached repeat sub-second. Much lower decode
= memory pressure or wrong flags.

## 4. Known-good flag set (unified-memory Mac, single user)

| Flag | Value | Why |
|---|---|---|
| `-c` | 65536 | long sessions; drives KV ceiling + TUI context gauge |
| `-ngl` | 99 | full Metal offload |
| `--parallel` | 1 | single user; slot rotation breaks prefix-cache reuse and multiplies KV |
| `-fa` | on | required for KV quantization; faster attention |
| `-ctk` / `-ctv` | q8_0 | KV ~8× smaller than f16, near-lossless |
| `-b` / `-ub` | 4096 / 1024 | prefill throughput |
| `--host` / `--port` | 127.0.0.1 / 8080 | local only |

Verify flags with `llama-server --help` on the installed build before editing a serve
script — defaults and allowed values differ between builds.

## 5. Applying changes

1. Edit the serve script (`~/.local/bin/qwen4-serve`); validate with `bash -n`.
2. Comment WHY each flag is set in the script.
3. Ask Greg to restart from his own terminal (`pkill -f llama-server && qwen4-serve`) —
   never restart the server from an agent session that depends on it.
4. Re-run checks 1 and 3; report before/after RSS and benchmark numbers.
