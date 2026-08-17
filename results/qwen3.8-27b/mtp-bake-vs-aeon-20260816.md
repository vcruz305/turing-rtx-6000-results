# Official Qwen3.8-27B Q4 MTP bake vs AEON — Turing RTX 6000

Date: 2026-08-16. GPU: Quadro RTX 6000, SM75, 23040 MiB. Binary: `llama-cpp-mtp` **dd1ea52 (519)**.

Stock files on `F:/qwen38-27b-gguf/` were reconverted **with** MTP (`qwen35.nextn_predict_layers=1`, `blk.64.nextn.*`). Same card / same binary as the AEON bake sitting.

## llama-bench (no spec)

```text
llama-bench -m <file> -ngl 99 -fa 1 -p 512 -n 128 -r 3
```

| File | Size | params | pp512 | tg128 |
|---|---:|---:|---:|---:|
| Stock Q4 **before** bake | 15.40 GiB | 26.90 B | 722 | 24.36 |
| **Stock Q4 + MTP bake** | 15.65 GiB | 27.32 B | **719.55 ± 10.27** | **24.40 ± 0.04** |
| AEON Q4 bake | 15.65 GiB | 27.32 B | 720.54 ± 11.95 | **24.42 ± 0.05** |

A first CPU-only pass (`CUDA_VISIBLE_DEVICES=-1` leftover) printed 2.78 tg — discarded. GPU row above is the one to quote.

## HTTP MTP sweep

Server: `-ngl 99 -fa on -c 8192 -np 1 -b 512 -ub 512 -ctk q4_0 -ctv q4_0 --jinja --reasoning off`.
Metric: `timings.predicted_per_second`, 192-token greedy, 2 samples after 64-tok warmup.

| Config | Stock Q4 | AEON Q4 | Δ |
|---|---:|---:|---:|
| spec off | 23.56 | 23.53 | +0.03 |
| `draft-mtp` n-max 1 | 33.86 (85/105) | 33.39 | +0.47 |
| **`draft-mtp` n-max 2** | **35.81** (106/169) | **34.53** (103/175) | **+1.28** |
| n-max 3 | 33.48 | 32.95 | +0.53 |
| n-max 4 | 30.99 | 28.57 | +2.42 |

Winner on both files: **n-max 2**. Stock is +52% vs its own no-spec HTTP. Do **not** put 35.81 in the llama-bench table.

VRAM after load (stock): none 16107 · n2 16820 · n4 17122 MiB.

## sixcat (`--limit 20 --max-minutes 30`, thinking off)

Stock sixcat was **without** MTP serve (`draft-mtp` died: no heads yet). AEON was Q4 + MTP + 256k.

| | Stock Q4 no-MTP | AEON Q4 + MTP |
|---|---:|---:|
| overall | **82.1** | **80.0** |
| knowledge | 87.5 | 90.0 |
| math | 40.0 | 35.0 |
| truth | 85.0 | 80.0 |
| instruct | 80.0 | 75.0 |
| code | 100 | 100 |
| tools | 100 | 100 |

Raw: `sixcat-stock-q4km.json`, AEON `../qwen3.8-27b-aeon-ultimate/sixcat.json`.

## Copy-paste (stock, 256k not re-timed after bake)

```text
llama-server.exe ^
  -m F:\qwen38-27b-gguf\Qwen3.8-27B-Q4_K_M.gguf ^
  -a qwen38-27b --host 127.0.0.1 --port 8085 ^
  -ngl 99 -fa on -c 8192 -np 1 -b 512 -ub 512 ^
  -ctk q4_0 -ctv q4_0 --jinja --reasoning off ^
  --spec-type draft-mtp --spec-draft-n-max 2
```
