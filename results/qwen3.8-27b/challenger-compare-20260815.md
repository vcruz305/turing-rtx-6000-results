# Qwen3.8-27B challenger compare — Turing RTX 6000

2026-08-15 09:17–09:39 PDT. One Quadro RTX 6000 24 GB (SM 75, driver 582.08).

Stock was **not** on :8085 when this started (GPU idle). Baseline is the local `vcruz305` K-quants already on `F:/qwen38-27b-gguf/`.

## What was measured

| Model | File | Bytes | llama-bench size | params |
|---|---|---:|---:|---:|
| Stock `vcruz305` Q6_K | `F:/qwen38-27b-gguf/Qwen3.8-27B-Q6_K.gguf` | 22,082,529,632 | 20.56 GiB | 26.90 B |
| Stock Q4_K_M | `…/Qwen3.8-27B-Q4_K_M.gguf` | 16,547,400,032 | 15.40 GiB | 26.90 B |
| [Blackfrost ABLITERATED](https://huggingface.co/Blackfrost-AI/Qwen3.8-27B-ABLITERATED-GGUF) Q6_K | `…/challengers/blackfrost/Qwen3.8-27B-ABLITERATED-Q6_K.gguf` | 22,082,531,520 | 20.56 GiB | 26.90 B |
| [0xKitkat Aggressive v4](https://huggingface.co/0xKitkat/Qwen3.8-27B-Uncensored-Aggressive) Q5_K_M | `…/challengers/kitkat/…-Q5_K_M.gguf` | 19,535,701,792 | 18.18 GiB | **27.32 B** |
| Kitkat Q4_K_M | `…/challengers/kitkat/…-Q4_K_M.gguf` | 16,810,714,912 | 15.65 GiB | **27.32 B** |

Kitkat Q6_K is **mixed Q6_K+Q8_0, 27.46 GB / 27.32 B**. It will not `-ngl 99` on this 24 GB card. Not loaded.

## llama-bench (pp512 / tg128)

Same binary for every row: `C:/Users/Vic/llama-cpp-mtp/build/bin/Release/llama-bench.exe` build **dd1ea52 (519)**, `-ngl 99 -fa 1`. Do not mix Ada 48 GB numbers into this table.

| Model | Prefill pp512 | Decode tg128 | vs stock same-class decode |
|---|---:|---:|---|
| Stock Q6_K **today** | **667.05 ± 8.14** | **18.01 ± 0.03** | — |
| Stock Q6_K sealed 08-14 09:34 | 653.58 ± 8.99 | 18.00 ± 0.04 | same class |
| Stock Q6_K sealed 08-14 12:33 | 650.09 ± 13.64 | 17.88 ± 0.03 | same class |
| Blackfrost Q6_K | 662.06 ± 9.81 | **17.94 ± 0.04** | **tie** |
| Kitkat Q5_K_M | 690.96 ± 9.19 | **21.68 ± 0.04** | +20% vs stock Q6 (lighter quant) |
| Stock Q4_K_M today | 698.85 ± 14.68 | **24.02 ± 0.04** | — |
| Stock Q4_K_M sealed 12:33 | 720.40 ± 13.13 | 24.16 ± 0.07 | same class |
| Kitkat Q4_K_M | 699.89 ± 10.30 | **24.18 ± 0.07** | **tie** vs stock Q4 |

Blackfrost is the same dense 26.90 B Q6_K as stock. Throughput is noise. Kitkat is a heavier 27.32 B bake (`lm_head` / extra tensors kept hotter); at Q4 it still matches stock Q4 decode.

HTTP smoke (not a bench): stock 19.5 tok/s, Blackfrost 19.3, Kitkat Q5 22.4. Matches `tg`, do not quote as the number.

## Hermes loop-gate (scripted tools)

`hermes_loop_gate.py`, 20 tasks, 8k ctx, `-ngl 99 -fa on --jinja --reasoning off`, server `b537-38406d5`. This is **weights + llama-server**, not native Hermes CLI.

| Run | pass | mean tools | HIT_CAP | parse-fail | dups |
|---|---:|---:|---:|---:|---:|
| Stock Q6 sealed 08-14 | **17/20** | 1.6 | 0 | 0 | 0 |
| Stock Q6 **today** | **16/20** | 2.4 | 0 | 0 | 0 |
| Blackfrost Q6 | **15/20** | 3.85 | **1** | 0 | **1** |
| Kitkat Q5 | **18/20** | 2.05 | 0 | 0 | 0 |

Baked prompt tax on the “Say only QWEN38_READY” smoke: stock **21** prompt tokens, Kitkat **122**, Blackfrost **291**.

Shared fail: `06_chain_search_read` (all four). Kitkat uniquely **passed** `17_mkdir_then_write`. Blackfrost uniquely **HIT_CAP** on `16_perm_denied_no_loop` (30 tools, 6 dups).

Not quoted: sealed native 8k 3/7 (`n_tools=0` / `-Q` footer). Native 256k had 5 `TimeoutExpired` mapped to hit_cap — that is 18 tok/s, not a loop.

## Fit / serve notes

- Largest full-GPU stock K-quant remains **Q6_K 20.56 GiB**.
- Blackfrost Q6_K fits the same slot.
- Kitkat Q6_K does **not**. Use their Q5_K_M (18.18 GiB) or Q4_K_M (15.65 GiB).
- Kitkat v4 locks thinking closed in the GGUF template. Stock / Blackfrost still need `--reasoning off` for this gate.
- No mmproj / vision path was loaded.

## Bottom line

- **Speed:** Blackfrost Q6 = stock Q6 (~18 tg). Kitkat Q4 = stock Q4 (~24 tg). Kitkat Q5 sits in between (~22 tg).
- **Tool-use:** Kitkat Q5 **18/20**, best of the four. Stock 16–17/20. Blackfrost **15/20** and the only HIT_CAP — the 291-token baked prompt does not help this gate.
- These are abliterated / uncensored weight edits. This report is throughput + Hermes tool-stop, **not** a refusal bench.

Raw: `F:/qwen38-27b-gguf/logs/llama-bench-{stock,blackfrost,kitkat}-*.md`, `loop_gate_*.json`, `challenger-loop-gate-compare.md`.
