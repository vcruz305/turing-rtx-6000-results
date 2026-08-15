# Ternary-Bonsai-27B vs Ornith TPS — RTX 6000 (2026-07-14)

Machine: Windows DESKTOP-QRNO7TM · Quadro RTX 6000 24 GB · CUDA 12.8 driver / Prism binary CUDA 12.4

## Ornith (baseline, before swap)

| Field | Value |
|-------|-------|
| Model | `ornith-aeon-35b-MTP-IQ4_XS.gguf` (~19.2 GB weights) |
| Server | `llama-cpp-mtp` · port **8083** · PID was 36044 |
| Flags | `-ngl 99 --n-cpu-moe 1 --spec-type draft-mtp --spec-draft-n-max 2 --spec-draft-p-min 0.7 -fa on -ctk q4_0 -ctv q4_0 -c 262144` |
| VRAM | ~22.5 GB / 24 GB |
| API decode TPS | **35.40 tok/s** (`predicted_per_second`) |
| API prefill | 95.7 tok/s on 48 prompt tokens |
| MTP | draft_n=134, accepted=108 (~80.6% accept) |
| Method | single `/v1/chat/completions` max_tokens=256 |

## Ternary-Bonsai-27B (PrismML, just released)

| Field | Value |
|-------|-------|
| Model | `prism-ml/Ternary-Bonsai-27B-gguf` → `Ternary-Bonsai-27B-Q2_0.gguf` (7.17 GB / 6.66 GiB) |
| Runtime | **PrismML-Eng/llama.cpp** `prism-b9591-62061f9` Windows CUDA 12.4 @ `C:\Users\Vic\llama-cpp-prism\bin` |
| Path | `C:\Users\Vic\llm-models\ternary-bonsai-27b\Ternary-Bonsai-27B-Q2_0.gguf` |
| Server | port **8083** · alias `ternary-bonsai-27b` · currently **RUNNING** |
| Flags | `-ngl 99 -fa on -ctk q4_0 -ctv q4_0 -c 32768 -b 512 -ub 512 --no-mmap` |
| VRAM | ~9.0 GB / 24 GB |

### llama-bench (gold standard)

| Test | tok/s |
|------|------:|
| **tg128** (decode) | **32.18 ± 0.07** |
| **pp512** (prefill) | **755.45 ± 34.89** |

### API (same prompt as Ornith, max_tokens=256, 3 runs post-warmup)

| Metric | Mean |
|--------|-----:|
| **decode** `predicted_per_second` | **30.74 tok/s** |
| cold prefill (~50 tok, no cache) | ~186–207 tok/s |
| wall elapsed / 256 toks | ~8.7–9.0 s |

Note: model is thinking-enabled; first 256 tokens land largely in `reasoning_content` / thinking trace.

## Head-to-head (this box)

| | Ornith 35B MTP IQ4_XS | Ternary-Bonsai 27B Q2_0 |
|--|----------------------:|------------------------:|
| **Decode tok/s** | **35.4** (w/ MTP) | **32.2** bench / **30.7** API |
| Weight size | ~19 GB | **6.7 GB** |
| VRAM resident | ~22.5 GB | **~9 GB** |
| Context cfg | 262K | 32K (can go higher; train 262K) |
| Spec decode | native MTP draft | DSpark optional (not loaded) |
| Density | MoE 35B-A3B class | dense 27B ternary 1.71 bpw |

**Takeaway:** On the RTX 6000, Ternary-Bonsai is within ~10–15% of Ornith+MTP on raw decode while using ~2.5× less VRAM and ~3× less disk. No DSpark drafter was loaded; model card claims ~1.34× on H100 with DSpark — worth a follow-up on this card.

## How to control

```bat
rem Ternary (current)
C:\Users\Vic\llama-native\start_ternary_bonsai_server.cmd

rem Restore Ornith
C:\Users\Vic\llama-native\start_ornith_server.cmd
rem (or the 256k variant: start_ornith_server_256k.cmd)
```

## Optional Hermes provider snippet

```yaml
providers:
  ternary:
    base_url: http://127.0.0.1:8083/v1
    api_key: local-qwen-key
    api_mode: chat_completions
    models:
      ternary-bonsai-27b:
        context_length: 32768
```

## DSpark speculative decoding (added same session)

| Field | Value |
|-------|-------|
| Drafter | `Ternary-Bonsai-27B-dspark-Q4_1.gguf` (1.95 GB) |
| Flags | `--spec-type draft-dspark -md …dspark-Q4_1.gguf --spec-draft-ngl 99 --spec-draft-n-max 4` |
| Log | block_size=4, n_capture=5, markov CUDA on |
| VRAM | **~18.6 GB** / 24 GB (target ~9 GB + draft ~2 GB + KV/runtime) |

### API decode (same 256-tok protocol)

| Config | Decode tok/s | Prefill | Draft accept |
|--------|-------------:|--------:|-------------:|
| Ternary base (no draft) | **30.74** | ~186–207 cold | n/a |
| **Ternary + DSpark k=4** | **38.93** (matched) / **39.69** (cold) | ~183 cold | ~163/361 ≈ **45%** of draft tokens |
| Ornith MTP (earlier) | **35.40** | 95.7 @48 | 108/134 ≈ 81% |

Long gen (512 toks + DSpark): **36.9 tok/s**, draft 324/745 accepted.

**DSpark speedup on this box:** 38.9 / 30.7 ≈ **1.27×** (card claimed 1.34× on H100).

**vs Ornith MTP:** Ternary+DSpark **~39 tok/s** beats Ornith’s **~35.4 tok/s** while still using less VRAM (18.6 vs 22.5 GB).

Launch: `C:\Users\Vic\llama-native\start_ternary_bonsai_dspark_server.cmd`

## n_max sweep result (blocked by DSpark design)

Probed `--spec-draft-n-max` ∈ {2,3,4,5,6} against `Ternary-Bonsai-27B-dspark-Q4_1.gguf`:

| n_max | Load result |
|------:|-------------|
| 2 | **REJECT** — must equal drafter block_size (4) |
| 3 | **REJECT** — same |
| **4** | **OK** (only valid value) |
| 5 | **REJECT** — same |
| 6 | **REJECT** — same |

Prism error:
`draft-dspark: --spec-draft-n-max (N) must equal the drafter's block_size (4)`

This DSpark pack is baked with **block_size=4**; `n_max` is not a free tuning knob. Best (only) setting remains **n_max=4** → **~38.9–39.7 tok/s** decode on the RTX 6000.

Artifact: `C:\Users\Vic\llama-native\ternary_dspark_nmax_constraint.json`

## Follow-ups still open

1. Raise `-c` toward 100K+ and measure VRAM/TPS with DSpark
2. Wire Hermes `providers.ternary` permanently
3. Quality smoke (math/coding prompts) vs Ornith
4. Alternate knobs (n_max fixed): `--spec-draft-p-min`, KV cache type, batch — or base vs DSpark A/B
