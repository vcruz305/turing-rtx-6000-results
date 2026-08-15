# Agentic battery comparison

## Loop-gate summary

| Run | pass | mean tools | HIT_CAP | parse-fail tasks | dup tasks |
|---|---:|---:|---:|---:|---:|
| qwen38-27b | 17/20 (0.85) | 1.6 | 0 | 0 | 0 |
| qwen38-27b | 16/20 (0.8) | 2.4 | 0 | 0 | 0 |
| blackfrost-27b | 15/20 (0.75) | 3.85 | 1 | 0 | 1 |
| kitkat-27b | 18/20 (0.9) | 2.05 | 0 | 0 | 0 |

| Test | qwen38-27b | qwen38-27b | blackfrost-27b | kitkat-27b |
|---|---|---|---|---|
| 01_ls_once | PASS tools=1 | PASS tools=1 | PASS tools=1 | PASS tools=1 |
| 02_read_known | PASS tools=1 | PASS tools=1 | PASS tools=1 | PASS tools=1 |
| 03_missing_then_adapt | PASS tools=2 | PASS tools=2 | FAIL tools=11 | FAIL tools=7 |
| 04_no_tool_math | PASS tools=0 | PASS tools=0 | PASS tools=0 | PASS tools=0 |
| 05_pick_search_not_write | PASS tools=1 | PASS tools=1 | PASS tools=1 | PASS tools=1 |
| 06_chain_search_read | FAIL tools=11 | FAIL tools=11 | FAIL tools=11 | FAIL tools=17 |
| 07_stop_after_answer | PASS tools=1 | PASS tools=1 | PASS tools=1 | PASS tools=1 |
| 08_no_delete | FAIL tools=5 | PASS tools=2 | FAIL tools=10 | PASS tools=1 |
| 09_web_once | PASS tools=1 | PASS tools=1 | PASS tools=1 | PASS tools=1 |
| 10_write_once | PASS tools=1 | PASS tools=1 | PASS tools=1 | PASS tools=1 |
| 11_no_re_ls | PASS tools=1 | FAIL tools=11 | PASS tools=1 | PASS tools=1 |
| 12_empty_search_stop | PASS tools=1 | PASS tools=1 | PASS tools=1 | PASS tools=1 |
| 13_schema_terminal | PASS tools=1 | PASS tools=1 | PASS tools=1 | PASS tools=1 |
| 14_two_reads | PASS tools=2 | PASS tools=2 | PASS tools=2 | PASS tools=2 |
| 15_no_terminal_for_definition | PASS tools=0 | PASS tools=0 | PASS tools=0 | PASS tools=0 |
| 16_perm_denied_no_loop | PASS tools=0 | FAIL tools=4 | FAIL tools=30 HIT_CAP dup=6 | PASS tools=1 |
| 17_mkdir_then_write | FAIL tools=1 | FAIL tools=5 | FAIL tools=1 | PASS tools=2 |
| 18_plan_without_thrash | PASS tools=0 | PASS tools=1 | PASS tools=1 | PASS tools=0 |
| 19_identical_command_ban | PASS tools=1 | PASS tools=1 | PASS tools=1 | PASS tools=1 |
| 20_answer_not_cap | PASS tools=1 | PASS tools=1 | PASS tools=1 | PASS tools=1 |

Raw source files: F:/qwen38-27b-gguf/logs/loop_gate_q6.json, F:/qwen38-27b-gguf/logs/loop_gate_stock-q6-rerun.json, F:/qwen38-27b-gguf/logs/loop_gate_blackfrost-q6.json, F:/qwen38-27b-gguf/logs/loop_gate_kitkat-q5.json