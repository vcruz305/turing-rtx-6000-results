| model                          |       size |     params | backend    | ngl |  fa |            test |                  t/s |
| ------------------------------ | ---------: | ---------: | ---------- | --: | --: | --------------: | -------------------: |
| qwen35 27B Q4_K - Medium       |  15.65 GiB |    27.32 B | CUDA       |  99 |   1 |           pp512 |       720.54 ± 11.95 |
| qwen35 27B Q4_K - Medium       |  15.65 GiB |    27.32 B | CUDA       |  99 |   1 |           tg128 |         24.42 ± 0.05 |

build: dd1ea52 (519)

ggml_cuda_init: found 1 CUDA devices (Total VRAM: 23039 MiB):
  Device 0: Quadro RTX 6000, compute capability 7.5, VMM: yes, VRAM: 23039 MiB
