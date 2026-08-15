# Qwen3.8-27B on Turing RTX 6000 (24 GB)

[![License: MIT](https://img.shields.io/badge/license-MIT-lightgrey)](LICENSE)

Copy-paste serve for **[vcruz305/Qwen3.8-27B-GGUF](https://huggingface.co/vcruz305/Qwen3.8-27B-GGUF)** with **llama.cpp** on a single **Turing Quadro RTX 6000 (SM 75, 24 GB, 2019)**.

This is **not** the [Ada 48 GB recipe](https://github.com/vcruz305/Qwen3.8-27B-Ada-RTX-6000) and **not** a Blackwell / NVFP4 / vLLM pack. Turing 24 GB only.

- Official **BF16** trunk GGUFs (no MTP — extra nextn head steals KV on a 24 GB card)
- **Q2/Q3 are imatrix**; Q4+ are plain K-quants
- Fixed chat template (official 3.8 empty-`<think>` wrap is replaced)
- Measured **pp512 / tg128** on this card (2026-08-14)
- **Q8_0 (26.62 GiB) does not fit** 24 GB

---

## Requirements

| Component | Detail |
|---|---|
| Hardware | 1× Turing Quadro RTX 6000, 24 GB, SM 75 (not Ada RTX 6000 / Pro) |
| Runtime | llama.cpp built **with CUDA** (`-DGGML_CUDA=ON`, sm_75) |
| CLI | `hf` (Hugging Face CLI) or `huggingface-cli`, `curl` |
| This box | `LLAMA_DIR=C:/Users/Vic/llama-cpp-mtp/build/bin/Release` |

## Quick start

```bash
./download.sh          # Q4_K_M (~15.4 GiB) into ./models
./start.sh             # llama-server on :8085, waits until /health
curl http://127.0.0.1:8085/v1/models
./stop.sh
```

Override the quant: `QUANT=Q6_K ./download.sh && QUANT=Q6_K ./start.sh`

256k context (Q6_K measured on this card with q4 KV):

```bash
QUANT=Q6_K CTX=262144 CTK=q4_0 CTV=q4_0 ./start.sh
```

## Measured (this box)

Z8 Quadro RTX 6000, 2026-08-14 12:33–12:35 PDT. Driver 582.08, llama.cpp CUDA `dd1ea52` (519), `ngl 99`, flash-attn on, `pp512` / `tg128`. **One GPU.**

| Quant | Size | Prefill pp512 | Decode tg128 |
|---|---:|---:|---:|
| **Q4_K_M** | 15.40 GiB | **720.40 ± 13.13** | **24.16 ± 0.07** |
| Q6_K | 20.56 GiB | 650.09 ± 13.64 | 17.88 ± 0.03 |

Morning Q6_K on the same card / same build (09:34 PDT, separate sitting): pp512 **653.58 ± 8.99**, tg128 **18.00 ± 0.04**. Same class; do not average them into a third number.

**Default pick: Q4_K_M.** Leaves KV headroom. Q6_K fits weights and holds native 262k with `-ctk q4_0 -ctv q4_0`. Q8_0 does not load.

No Q2/Q3/Q5/Q8 llama-bench on this Turing card yet — do not invent rows.

Re-run: `./bench.sh`

Raw log in this repo: [`logs/llama-bench-turing6000-20260814_123315.log`](logs/llama-bench-turing6000-20260814_123315.log)

Ada 48 GB (same GGUFs, different card): [Qwen3.8-27B-Ada-RTX-6000](https://github.com/vcruz305/Qwen3.8-27B-Ada-RTX-6000) — Q4_K_M decode **46.0** tok/s.

## Scripts

| Script | What it does |
|---|---|
| `download.sh` | Fetches one GGUF from `vcruz305/Qwen3.8-27B-GGUF` into `./models` |
| `start.sh` | Starts `llama-server` (`.exe` on this Windows box), writes `.llama.pid` / `.llama.log`, polls `/health` |
| `stop.sh` | Kills the pid, leaves the log |
| `bench.sh` | `llama-bench` pp512 / tg128 on the downloaded file |

Config is env vars (`QUANT`, `PORT`, `LLAMA_DIR`, `CTX`, `CTK`, `CTV`).

## Serve flags that matter

```bash
CUDA_VISIBLE_DEVICES=0 llama-server \
  -m models/Qwen3.8-27B-Q4_K_M.gguf \
  -a qwen38-27b \
  --host 127.0.0.1 --port 8085 \
  -ngl 99 -fa on -b 512 -ub 512 -c 32768 -np 1 \
  --jinja --reasoning-format deepseek
```

| Flag | Why |
|---|---|
| `-ngl 99` | full GPU |
| `-fa on` | flash-attn; measured +0.3 tg vs off |
| `-b 512 -ub 512` | best pp512 on this card (681 vs 669 at `-b 2048`); tg unchanged |
| `-c 32768` | safe default on 24 GB at Q4 |
| `-c 262144 -ctk q4_0 -ctv q4_0` | native 256k; costs ~0.5 tg vs f16 KV |
| `--jinja` | use the template baked in the GGUF (empty-think fix) |
| `--reasoning-format deepseek` | strip `<think>` into `reasoning_content` for agents |

Speed sweep 2026-08-15 (same card / `dd1ea52`): Q4 tg **24.36** with `-fa on`. Native `llama-native` build is **21.68** — do not use it. Q2 only reaches **28.46** tg (45% of bandwidth). Ngram spec does not raise first-pass unique prose. Full rows: `F:/qwen38-27b-gguf/logs/turing-speed-sweep-20260815.md`.

## API

```bash
curl http://127.0.0.1:8085/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"qwen38-27b","messages":[{"role":"user","content":"Plan a local coding agent."}]}'
```

## What this repo is not

- **Ada RTX 6000 48 GB** — ~2× decode at Q4. Use [the Ada recipe](https://github.com/vcruz305/Qwen3.8-27B-Ada-RTX-6000).
- **Blackwell** — SparkInfer / SM100 / GB10 kernels. This card is SM75.
- **vLLM + these GGUFs** — use vLLM when you have NVFP4/FP8 safetensors, not K-quants.
- **MTP / mmproj** — this pack is the 64-layer language trunk.
- **Q8_0** — 26.62 GiB, will not load on 24 GB.

## Credits

- [Qwen/Qwen3.8-27B](https://huggingface.co/Qwen/Qwen3.8-27B) — base weights
- [vcruz305/Qwen3.8-27B-GGUF](https://huggingface.co/vcruz305/Qwen3.8-27B-GGUF) — K-quants + imatrix Q2/Q3
- [llama.cpp](https://github.com/ggml-org/llama.cpp)
