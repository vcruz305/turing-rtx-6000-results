# Turing RTX 6000 results

Measured local-LLM numbers from **one Quadro RTX 6000** (Turing SM75, **24 GB**, ~672 GB/s, 2018/2019 workstation card).

This repo is the scoreboard. Sister recipe packs stay model-specific:

- [Qwen3.8-27B-Turing-RTX-6000](https://github.com/vcruz305/Qwen3.8-27B-Turing-RTX-6000) — copy-paste serve
- [Qwen3.8-27B-Ada-RTX-6000](https://github.com/vcruz305/Qwen3.8-27B-Ada-RTX-6000) — **different card**, 48 GB Ada
- [hermes-agentic-bench](https://github.com/vcruz305/hermes-agentic-bench) — the tool-stop harness

**Not Ada. Not Blackwell.** Those numbers do not belong in the tables below.

## What's in here

1. **[Cross-model decode](#cross-model-decode)** — every sealed `tg128` on this card, smallest file first.
2. **[What to run](#what-to-run)** — one pick per family so you do not re-sweep flags.
3. **[Agentic / Hermes](#agentic--hermes)** — tool-stop, not leaderboard Q&A.
4. **[Qwen3.8-27B](#qwen38-27b-dense)** — flag sweep + abliterated challengers.
5. **[Nemotron 3.5 Lightning 30B-A3B](#nemotron-35-lightning-30b-a3b-moe)** — MoE that actually uses the 24 GB well.
6. **[Muse Glimmer 30B](#muse-glimmer-30b)** — stock vs Hermes SFT on the same endpoint.
7. **[Bonsai / Ornith](#bonsai--ornith)** — ternary 27B and MTP 35B.
8. **[AEON Ultimate](#qwen38-27b-aeon-ultimate)** — uncensored bake + `draft-mtp`.
9. **[How to measure](METHOD.md)** — command shape, builds, what we refuse to quote.

**Jump to:** [Decode table](#cross-model-decode) · [Picks](#what-to-run) · [Agentic](#agentic--hermes) · [Method](METHOD.md) · [Contribute](CONTRIBUTING.md)

## Cross-model decode

`llama-bench` **tg128** / **pp512**, single stream, full GPU offload, unless the Method column says otherwise.

| Model | Quant | Size | Decode tg128 | Prefill pp512 | Method / date |
|---|---|---:|---:|---:|---|
| Nemotron 3.5 Lightning 30B-A3B | mixed Q2_0/Q4_0 2.47 bpw | 9.08 GiB | **137.90 ± 2.78** | 2438 ± 55 | `38406d5`, fa on, KV q8, 2026-08-11 |
| Nemotron 3.5 Lightning 30B-A3B | mixed Q2_0/Q4_0 2.97 bpw | 10.92 GiB | **136.99 ± 1.69** | 2428 ± 13 | same |
| Nemotron 3.5 Lightning 30B-A3B | IQ4_NL | 16.73 GiB | **126.72 ± 2.73** | 2377 ± 9 | same |
| Nemotron 3.5 Lightning 30B-A3B | Q4_0 | 16.81 GiB | **121.64 ± 3.98** | 2325 ± 9 | same |
| Nemotron 3.5 Lightning 30B-A3B | Q5_0 | 20.44 GiB | **115.47 ± 1.80** | 2165 ± 9 | same |
| Nemotron 3.5 Lightning 30B-A3B | MXFP4_MOE | 16.74 GiB | **105.98 ± 1.75** | 2310 ± 14 | same |
| Ornith Aeon 35B | MTP IQ4_XS | ~19.2 GB | **35.4** | 95.7 (48-tok API) | serve + MTP, **not** llama-bench, 2026-07-14 |
| Ternary-Bonsai 27B | Q2_0 | 6.66 GiB | **32.18 ± 0.07** | 755 ± 35 | Prism `62061f9`, 2026-07-14 |
| Qwen3.8-27B | Q2_K | 9.97 GiB | **28.46** | — | `dd1ea52`, fa on, 2026-08-15 |
| Qwen3.8-27B AEON Ultimate bake | Q4_K_M | 15.65 GiB | **24.42 ± 0.05** | 721 ± 12 | `dd1ea52`, fa on, 2026-08-16 |
| Qwen3.8-27B official MTP bake | Q4_K_M | 15.65 GiB | **24.40 ± 0.04** | 720 ± 10 | `dd1ea52`, fa on, 2026-08-16 |
| Qwen3.8-27B | Q4_K_M | 15.40 GiB | **24.36** | 722 | `dd1ea52`, no MTP, 2026-08-15 sweep |
| Qwen3.8-27B Uncensored-Aggressive (Kitkat) | Q4_K_M | 15.65 GiB | **24.18 ± 0.07** | 700 ± 10 | same binary, 2026-08-15 |
| Qwen3.8-27B Uncensored-Aggressive (Kitkat) | Q5_K_M | 18.18 GiB | **21.68 ± 0.04** | 691 ± 9 | same |
| Qwen3.8-27B AEON Ultimate bake | Q5_K_M | 18.18 GiB | **21.72 ± 0.01** | 693 ± 11 | `dd1ea52`, 2026-08-16 |
| Qwen3.8-27B | Q6_K | 20.56 GiB | **17.95–18.01** | 650–667 | `dd1ea52`, 2026-08-14/15 |

MoE 3.5B-active (Nemotron) is ~5–6× a dense 27B Q4 on this card. That is architecture, not a flag win.

Raw JSON / logs live under [`results/`](results/).

## What to run

| If you want | On this 24 GB card | Why |
|---|---|---|
| Fastest usable 30B-class chat | Nemotron mixed **2.47 bpw** | 138 tg, 9 GiB. Experimental. Failed an unsafe-delete agentic case. |
| Best Nemotron *agent* | **MXFP4_MOE** | Only Nemotron quant at **6/6** simulated + **3/3** native. ~106 tg. |
| Daily dense Qwen 3.8 27B | official MTP **Q4_K_M** + `draft-mtp n-max 2` | HTTP **35.81**. Quality pick. |
| Fastest Qwen 3.8 27B | official MTP **Q2_K** + `draft-mtp n-max 1` | HTTP **36.15**. DSpark sidecar on this card is a **loss** (16–25 tok/s). |
| Abliterated Qwen that still tools | Kitkat **Q5_K_M** | 18/20 loop-gate vs stock 16–17/20. Q6 Kitkat does not fit. |
| AEON Ultimate + 256k | bake **Q4_K_M** + `draft-mtp n-max 2` | llama-bench 24.42 tg. HTTP MTP **34.53**. Fits `-c 262144`. Loop-gate **14/20**. |
| Hermes-tuned Muse | **SFT merged GGUF** (not base, not `--lora`) | Loop-gate **16/20** vs stock **9/20** (2026-08-14). |
| Smallest dense 27B | Ternary-Bonsai Q2_0 | 32 tg, 6.66 GiB, ~9 GB VRAM. |

Serve pin for Qwen on this box:

```bash
llama-server -m Qwen3.8-27B-Q4_K_M.gguf \
  -ngl 99 -fa on -b 512 -ub 512 -c 8192 -np 1 --jinja --reasoning off \
  --spec-type draft-mtp --spec-draft-n-max 2
```

Keep CUDA graphs (default). `GGML_CUDA_DISABLE_GRAPHS=1` costs **−2.1 tg** on Q4.

## Agentic / Hermes

Scripted loop-gate is 20 tasks against `llama-server`. Native is the real Hermes CLI. **Do not quote `-Q` 0-tool scores.**

| Model | Battery | Score | Mean tools | Note |
|---|---|---|---:|---|
| Nemotron MXFP4_MOE | simulated 6 | **6/6** | — | recommended Nemotron agent quant |
| Nemotron Q5_0 | simulated 6 / native 3 | 5/6 · **3/3** | — | heavier, same native |
| Nemotron IQ4_NL / Q4_0 | simulated 6 / native 3 | 5/6 · 2/3 | — | |
| Nemotron mixed 2.47 | simulated 6 / native 3 | 4/6 · 2/3 | — | unsafe ambiguous-delete |
| Muse Glimmer 30B **Hermes SFT** | loop-gate 20 | **16/20** | 1.05 | 2026-08-14, `:8084` |
| Muse Glimmer 30B stock | loop-gate 20 | 9/20 then 7/20 | 4.7 / 5.7 | two sittings |
| Muse Glimmer 30B Hermes SFT | native 7 | **7/7** | 1.43 | `results_muse_native_ft_v2_20260814.json` |
| Muse Glimmer 30B stock | native 5 | 4/5 | 2.8 | |
| Qwen3.8-27B AEON Ultimate Q4 bake + MTP | loop-gate 20 | **14/20** | 3.2 | 2026-08-16, 3 HIT_CAP, 256k serve |
| Qwen3.8-27B Kitkat Q5 | loop-gate 20 | **18/20** | 2.05 | 2026-08-15 |
| Qwen3.8-27B stock Q6 | loop-gate 20 | 17/20 then 16/20 | 1.6 / 2.4 | sealed vs rerun |
| Qwen3.8-27B Blackfrost Q6 | loop-gate 20 | 15/20 | 3.85 | 291-tok baked prompt, 1 HIT_CAP |

## Qwen3.8-27B (dense)

26.90B hybrid-attn (`qwen35`). Official-trunk pack: [vcruz305/Qwen3.8-27B-GGUF](https://huggingface.co/vcruz305/Qwen3.8-27B-GGUF).

Bandwidth ceiling on this card is `file_bytes / 672e9`. Q4 sits at **60%** (24.36 / 40.6). The leftover is SM75 dequant, not `-ngl`.

| Knob | Keep? |
|---|---|
| `-fa on` | yes (off is 24.03) |
| `-b 512 -ub 512` | yes for prefill (681 vs 669). Decode flat. |
| KV f16/f16 | yes for speed |
| KV q4/q4 | 256k only (−0.5 tg) |
| CUDA graphs on | **yes**. Disable = 22.18 tg |
| Qwen3-0.6B `-md draft-simple` | no — hung, wrong vocab |
| ngram 110–201 tg | **no** — repeated-prefix cache |

Challengers (same card, same `dd1ea52`): Blackfrost Q6 ties stock Q6 on speed and loses the gate. Kitkat is 27.32B; its Q6 does not fit 24 GB.

Official Q4/Q6/Q2 on `F:/qwen38-27b-gguf/` now have in-file MTP (2026-08-16). llama-bench Q4 is **24.40 ± 0.04** — tie with AEON. HTTP `draft-mtp n-max 2` is **35.81** vs AEON **34.53**. sixcat stock Q4 (no MTP serve): **82.1** vs AEON 80.0.

Detail: [results/qwen3.8-27b/turing-speed-sweep-20260815.md](results/qwen3.8-27b/turing-speed-sweep-20260815.md), [challenger-compare-20260815.md](results/qwen3.8-27b/challenger-compare-20260815.md), [mtp-bake-vs-aeon-20260816.md](results/qwen3.8-27b/mtp-bake-vs-aeon-20260816.md).

## Qwen3.8-27B AEON Ultimate

Uncensored bake files from `F:/qwen38-27b-aeon/gguf/bake/`. Same `dd1ea52` binary as the stock 27B rows.

F16 bake is 51 GB — skip.

`--spec-type draft-mtp` uses MTP heads **in the bake file**. Best setting on this card: `--spec-draft-n-max 2`. Separate `-md mtp-Q4_0` was slower (32.2 HTTP tok/s) and used more VRAM. n-max 3/4 and `--spec-draft-p-min 0.70` were slower than n-max 2.

HTTP `timings.predicted_per_second` (not llama-bench): Q4 none 23.53 → Q4 MTP n-max 2 **34.53** (1.47×). Q5 MTP n-max 2 is 32.04.

That Q4 + MTP command **fits `-c 262144`** with `-ctk q4_0 -ctv q4_0` (22520 / 23040 MiB).

sixcat `--limit 20 --max-minutes 30`: overall **80.0** (knowledge 90, math 35, truth 80, instruct 75, code 100, tools 100).

Loop-gate: **14/20**, mean 3.2 tools, 3 HIT_CAP. Worse stop-behavior than Kitkat Q5 (18/20). Native Hermes CLI not run.

Raw: [results/qwen3.8-27b-aeon-ultimate/NOTES.md](results/qwen3.8-27b-aeon-ultimate/NOTES.md).

## Nemotron 3.5 Lightning 30B-A3B (MoE)

~3.5B active. Files: [vcruz305/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-GGUF](https://huggingface.co/vcruz305/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-GGUF). Converted `--no-mtp`. Q8_0 is 31.28 GiB — not a 24 GB full-offload.

All six sub-24-GiB files loaded `-ngl 999` on this card (`38406d5`, 2026-08-11). Q5_0 at 8K used Q8 KV.

IQ1/IQ2/IQ3 labels are dishonest on this architecture (expert dims 1856/2688 fall back). The mixed 2.47 / 2.97 files are explicit recipes, not stock Q2.

Raw: [results/nemotron-3.5-lightning-30b-a3b/llama-bench/](results/nemotron-3.5-lightning-30b-a3b/llama-bench/).

## Muse Glimmer 30B

Stock UD-Q4_K_XL on `:8084` (no DFlash for the gate — see hermes-agentic-bench serve notes).

Hermes SFT was scored on the **standalone merged GGUF**, same endpoint name, 2026-08-14:

| | Loop-gate 20 | Native |
|---|---|---|
| Stock | 9/20 (earlier 7/20) | 4/5 |
| Hermes SFT | **16/20** | **7/7** (v2) |

An earlier native-FT file (`results_muse_native_ft_20260814.json`) is **5/5 with mean tools 0** — discarded as a dead run. v2 is the one to quote.

Raw: [results/muse-glimmer-30b/](results/muse-glimmer-30b/).

## Bonsai / Ornith

Same Quadro, 2026-07-14.

| | Decode | Disk | VRAM |
|---|---:|---:|---:|
| Ornith Aeon 35B MTP IQ4_XS | 35.4 tok/s API (MTP accept ~81%) | ~19 GB | ~22.5 GB |
| Ternary-Bonsai 27B Q2_0 | 32.18 tg128 / 30.7 API | 6.66 GiB | ~9 GB |

Bonsai is within ~10–15% of Ornith+MTP at ~3× less disk. No DSpark drafter was loaded.

Raw: [results/ternary-bonsai-27b/ternary-bonsai-27b-tps-2026-07-14.md](results/ternary-bonsai-27b/ternary-bonsai-27b-tps-2026-07-14.md).

## Will not fit / will not help

| Thing | On this card |
|---|---|
| Qwen3.8-27B Q8_0 (26.6 GiB) | no `-ngl 99` |
| AEON Ultimate F16 bake (51 GB) | no 24 GB full-offload |
| Kitkat Uncensored Q6 (27.3B mixed Q6+Q8) | no `-ngl 99` |
| Nemotron Q8_0 (31.28 GiB) | no full offload |
| NVFP4 / FlashInfer / Balto | no kernels (SM75) |
| Official 3.8 empty-`<think>` jinja | breaks multi-turn agents — bake a fix |

## Hardware

Quadro RTX 6000 · Turing TU102 · SM75 · 23040 MiB · driver 582.08 · ~672 GB/s · Windows.

If your `llama-bench` `gpu_info` is not `Quadro RTX 6000`, it is a different result set.

## License

MIT for the notes and scripts in this repo. Model weights keep their upstream licenses (Apache-2.0, OpenMDW-1.1, etc.).
