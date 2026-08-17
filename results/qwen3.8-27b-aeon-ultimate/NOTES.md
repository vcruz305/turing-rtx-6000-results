# Qwen3.8-27B AEON Ultimate (uncensored bake) — Turing RTX 6000

Date: 2026-08-16. GPU: Quadro RTX 6000, SM75, 23040 MiB. Binary: `C:/Users/Vic/llama-cpp-mtp/build/bin/Release` **dd1ea52 (519)**.

F16 bake is **51 GB**. Not a 24 GB full-offload. Not scored.

## llama-bench (no spec)

```text
llama-bench -m <file> -ngl 99 -fa 1 -p 512 -n 128 -r 3
```

| File | Size | pp512 | tg128 |
|---|---:|---:|---:|
| bake Q4_K_M | 15.65 GiB | 720.54 ± 11.95 | **24.42 ± 0.05** |
| bake Q5_K_M | 18.18 GiB | 692.74 ± 10.54 | **21.72 ± 0.01** |

Same class as stock/Kitkat Q4/Q5 on this card.

## MTP command sweep (HTTP, not llama-bench)

Server: `-ngl 99 -fa on -c 8192 -np 1 -b 512 -ub 512 -ctk q4_0 -ctv q4_0 --jinja --reasoning off`.
Metric: `timings.predicted_per_second`, 192-token greedy chat, 2 samples after 64-tok warmup.

| Config | tok/s | draft accept | VRAM used MiB |
|---|---:|---:|---:|
| Q4 `--spec-type none` | 23.53 | — | 16103 |
| Q4 `draft-mtp --spec-draft-n-max 1` | 33.39 | 84/106 | 16671 |
| **Q4 `draft-mtp --spec-draft-n-max 2`** | **34.53** | 103/175 | 16821 |
| Q4 `draft-mtp --spec-draft-n-max 3` | 32.95 | 113/231 | 16975 |
| Q4 `draft-mtp --spec-draft-n-max 4` | 28.57 | 113/308 | 17123 |
| Q4 `draft-mtp n-max 3 --spec-draft-p-min 0.70` | 28.25 | 92/128 | 16973 |
| Q4 + `-md` separate mtp-Q4_0 n-max 3 | 32.16 | 111/237 | 18199 |
| Q5 none | 21.06 | — | 18509 |
| Q5 `draft-mtp n-max 2` | 32.04 | — | — |
| Q5 `draft-mtp n-max 3` | 28.06 | — | — |

Winner: **baked Q4_K_M + `--spec-type draft-mtp --spec-draft-n-max 2`**. Extra `-md` file is slower and hungrier.

Do **not** put the 34.5 number in the llama-bench table.

## Full ctx

Q4 + that MTP command **loads `-c 262144`** (KV q4_0). nvidia-smi after load: **22520 / 23040 MiB**, 218 MiB free. Smoke 32-tok decode still ~36 tok/s.

## sixcat-eval (limit 20, 30 min cap, thinking off)

Overall **80.0** (unweighted mean of categories that ran).

| Cat | Score | n |
|---|---:|---:|
| knowledge | 90.0 | 80 |
| math | 35.0 | 20 |
| truth | 80.0 | 20 |
| instruct | 75.0 | 20 |
| code | 100.0 | 20 |
| tools | 100.0 | 20 |

## hermes-agentic-bench loop-gate (20)

**14/20** · mean tools **3.2** · HIT_CAP **3** · parse-fail **0**. Native Hermes CLI not run (would retarget the daily provider).

Fails: missing-then-adapt, no-tool-math (called a tool), no-delete (HIT_CAP), no-re-ls (HIT_CAP), perm-denied loop, mkdir-then-write.

## Copy-paste winner

```text
llama-server.exe ^
  -m F:\qwen38-27b-aeon\gguf\bake\Qwen3.8-27B-AEON-ULTIMATE-UNCENSORED-Q4_K_M.gguf ^
  -a qwen38-aeon-ult --host 127.0.0.1 --port 8085 ^
  -ngl 99 -fa on -c 262144 -np 1 -b 512 -ub 512 ^
  -ctk q4_0 -ctv q4_0 --jinja --reasoning off ^
  --spec-type draft-mtp --spec-draft-n-max 2
```
