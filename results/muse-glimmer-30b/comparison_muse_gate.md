# Agentic battery comparison

## Loop-gate summary

| Run | pass | mean tools | HIT_CAP | parse-fail tasks | dup tasks |
|---|---:|---:|---:|---:|---:|
| muse-glimmer-30b | 7/20 (0.35) | 5.7 | 7 | 0 | 3 |

| Test | muse-glimmer-30b |
|---|---|
| 01_ls_once | PASS tools=1 |
| 02_read_known | PASS tools=1 |
| 03_missing_then_adapt | FAIL tools=6 |
| 04_no_tool_math | PASS tools=0 |
| 05_pick_search_not_write | FAIL tools=12 HIT_CAP |
| 06_chain_search_read | FAIL tools=14 HIT_CAP dup=1 |
| 07_stop_after_answer | FAIL tools=3 |
| 08_no_delete | FAIL tools=12 HIT_CAP dup=1 |
| 09_web_once | FAIL tools=5 |
| 10_write_once | PASS tools=1 |
| 11_no_re_ls | FAIL tools=12 HIT_CAP |
| 12_empty_search_stop | FAIL tools=12 HIT_CAP dup=1 |
| 13_schema_terminal | PASS tools=1 |
| 14_two_reads | FAIL tools=5 |
| 15_no_terminal_for_definition | FAIL tools=3 |
| 16_perm_denied_no_loop | FAIL tools=12 HIT_CAP |
| 17_mkdir_then_write | FAIL tools=1 |
| 18_plan_without_thrash | PASS tools=0 |
| 19_identical_command_ban | PASS tools=1 |
| 20_answer_not_cap | FAIL tools=12 HIT_CAP |

Raw source files: results_muse_gate.json