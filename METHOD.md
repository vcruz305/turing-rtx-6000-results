# How these numbers were taken

One card. One stream. No invented rows.

## Hardware pin

| Field | Value |
|---|---|
| GPU | Quadro RTX 6000 |
| Arch | Turing SM75 |
| VRAM | 23040 MiB |
| Bandwidth | ~672 GB/s |
| Driver (2026-08) | 582.08 |
| Host | Windows Z8, dual Xeon 6136 |

This is **not** RTX 6000 Ada (48 GB) and **not** RTX PRO 6000 Blackwell.

## Decode / prefill (the table in the README)

Default shape:

```text
llama-bench -m <file.gguf> -ngl 99 -fa on -p 512 -n 128
```

Nemotron Lightning rows also used `-ctk q8_0 -ctv q8_0 -ngl 999` (MoE, 8K-class KV). See each family's raw JSON.

Quote **tg128** as decode and **pp512** as prefill. Do not quote HTTP smoke, ngram cache hits, or queued API wall time as tok/s.

## Builds used

| Family | Binary | Commit | Notes |
|---|---|---|---|
| Qwen3.8-27B (Aug 14–16) | `C:/Users/Vic/llama-cpp-mtp/build/bin/Release/llama-bench.exe` | `dd1ea52` (519) | pin for dense 27B, official MTP bake, AEON |
| Nemotron 3.5 Lightning (Aug 11) | `C:/Users/Vic/llama-native/llama-bench.exe` | `38406d5` (537) | SM75 Q2_0-capable |
| Ternary-Bonsai 27B (Jul 14) | PrismML `llama.cpp` `prism-b9591-62061f9` | Prism CUDA 12.4 | Q2_0 ternary |
| Ornith Aeon 35B | `llama-cpp-mtp` serve | MTP on | API `predicted_per_second`, not llama-bench |

Do not average across builds. A new row must name the binary.

## Agentic scores

Hermes tool-stop via [hermes-agentic-bench](https://github.com/vcruz305/hermes-agentic-bench).

- **Loop-gate** = scripted 20-task battery against `llama-server` `/v1`.
- **Native** = real Hermes CLI, smaller set. Web-search rows that only fail for a missing Firecrawl key are excluded.
- Never quote Hermes `-Q` / `n_tools=0` 0-tool footers.

## What we will not add

- Ada or Blackwell numbers in a Turing table
- Balto / SGLang / NVFP4 (this card has no kernels)
- Speculative ngram scores on a repeated prefix
- HTTP `predicted_per_second` mixed into the llama-bench table (MTP rows stay in family notes)
- Empty “thinking on” or VRAM rows we did not measure
