| model                          |       size |     params | backend    | ngl |  fa |            test |                  t/s |
| ------------------------------ | ---------: | ---------: | ---------- | --: | --: | --------------: | -------------------: |
| qwen35 27B Q5_K - Medium       |  18.18 GiB |    27.32 B | CUDA       |  99 |   1 |           pp512 |       692.74 ± 10.54 |
| qwen35 27B Q5_K - Medium       |  18.18 GiB |    27.32 B | CUDA       |  99 |   1 |           tg128 |         21.72 ± 0.01 |

build: dd1ea52 (519)

ggml_cuda_init: found 1 CUDA devices (Total VRAM: 23039 MiB):
  Device 0: Quadro RTX 6000, compute capability 7.5, VMM: yes, VRAM: 23039 MiB
