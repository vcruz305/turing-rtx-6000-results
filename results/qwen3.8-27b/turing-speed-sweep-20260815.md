# Turing 6000 Qwen3.8-27B speed sweep — 2026-08-15

One Quadro RTX 6000 SM75 24 GB, ~672 GB/s. `llama-cpp-mtp` `dd1ea52` (519) unless noted. `-ngl 99`. Do not mix Ada or Orca numbers into this table.

Bandwidth ceiling = file_bytes / 672e9 (100%). Measured tg / ceiling = efficiency.

| Quant | File | Ceiling 100% | Sealed / today tg128 | Efficiency |
|---|---:|---:|---:|---:|
| Q4_K_M | 15.40 GiB | 40.6 | **24.36** | 60% |
| Q6_K | 20.56 GiB | 30.4 | **17.95** | 59% |
| Q2_K | 9.97 GiB | 62.8 | **28.46** | 45% |

## What moved

| Knob | tg128 | pp512 | Keep? |
|---|---:|---:|---|
| `-fa on` | **24.36** | 722 | **yes** (off 24.03 / 702) |
| `-fa auto` | 24.19 | 699 | no |
| KV f16/f16 | 24.11 | 700 | **yes for speed** |
| KV q8/q8 | 23.79 | 678 | 256k maybe |
| KV q4/q4 | 23.67 | 676 | **256k only** |
| mismatched KV | ~20.2 | 314–480 | never |
| `-b 512 -ub 512` | 24.08 | **681** | **yes** (best pp; tg flat) |
| `-b 2048 -ub 512` (old default) | 23.92 | 669 | worse pp |
| `-t 8` | 24.15 | 697 | optional |
| `-t 48` | 23.97 | 674 | no |
| `--prio 3` / mmap / mlock / nopo | 24.0–24.2 | ~690 | noise |
| **native** `7cb8576e7` | **21.68** | 693 | **do not use** |
| ngram-simple / ngram-mod first pass | 24.0 | — | no first-token win on unique prose |
| CUDA graphs **on** (default) | **24.31** | 710 | **keep** |
| `GGML_CUDA_DISABLE_GRAPHS=1` | **22.18** | 707 | never — −2.1 tg |
| `GGML_CUDA_GRAPH_OPT=1` | 24.14 | 696 | noise |
| Qwen3-0.6B `-md draft-simple` | hung on load | — | wrong family / vocab |

Ngram-mod run-2 hit 110–201 tok/s only when the second request repeated the same prefix. That is cache, not a recipe default.

## What will not close the 40% gap on this card

NVFP4, FlashInfer, FP8 DSpark, BF16 mamba (Balto / 5090). Smaller GGUF does not scale with bandwidth (Q2 is 45% efficient). No qwen35 draft on disk for real spec.

## Recipe

Pin `LLAMA_DIR=C:/Users/Vic/llama-cpp-mtp/build/bin/Release`.

```
llama-server -m Qwen3.8-27B-Q4_K_M.gguf -ngl 99 -fa on -b 512 -ub 512 -c 32768 -np 1 --jinja
```

256k: add `-ctk q4_0 -ctv q4_0` (pays ~0.5 tg).

Raw: `F:/qwen38-27b-gguf/logs/turing-speed-sweep-20260815.log`
