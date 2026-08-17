#!/usr/bin/env python3
from __future__ import annotations
import importlib.util, json, time
from pathlib import Path

AEON = Path(r"C:/Users/Vic/turing-rtx-6000-results/results/qwen3.8-27b-aeon-ultimate/run_sweep.py")
spec = importlib.util.spec_from_file_location("aeon_sweep", AEON)
sw = importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(sw)

ROOT = Path(r"C:/Users/Vic/turing-rtx-6000-results/results/qwen3.8-27b")
STOCK = Path(r"F:/qwen38-27b-gguf/Qwen3.8-27B-Q4_K_M.gguf")
sw.ROOT = ROOT
sw.ALIAS = "qwen38-27b-stock-mtp"

rec_path = ROOT / "mtp_sweep_stock_q4.json"
rec = {"gpu": "Quadro RTX 6000 Turing SM75 24GB", "date": time.strftime("%Y-%m-%d"), "model": str(STOCK), "rows": []}
if rec_path.exists():
    rec = json.loads(rec_path.read_text(encoding="utf-8"))
done = {r["name"] for r in rec.get("rows", []) if r.get("ok")}

configs = [
    {"name": "q4_none", "extra": ["--spec-type", "none"]},
    {"name": "q4_mtp_n1", "extra": ["--spec-type", "draft-mtp", "--spec-draft-n-max", "1"]},
    {"name": "q4_mtp_n2", "extra": ["--spec-type", "draft-mtp", "--spec-draft-n-max", "2"]},
    {"name": "q4_mtp_n3", "extra": ["--spec-type", "draft-mtp", "--spec-draft-n-max", "3"]},
    {"name": "q4_mtp_n4", "extra": ["--spec-type", "draft-mtp", "--spec-draft-n-max", "4"]},
]
for cfg in configs:
    if cfg["name"] in done:
        print("skip", cfg["name"], flush=True)
        continue
    row = {"name": cfg["name"], "ok": False}
    print("SERVE", cfg["name"], flush=True)
    try:
        sw.start_server(STOCK, cfg["extra"], ctx=8192)
        if not sw.wait_health(300):
            row["error"] = "health_timeout"
        else:
            row["gpu_after_load"] = sw.gpu()
            sw.chat_once(64)
            samples = [sw.chat_once(192) for _ in range(2)]
            row["samples"] = samples
            tps = [s.get("predicted_per_second") or 0 for s in samples]
            row["tps_mean"] = sum(tps) / len(tps)
            row["ok"] = True
    except Exception as e:
        row["error"] = f"{type(e).__name__}: {e}"
    finally:
        sw.kill_server()
    rec.setdefault("rows", []).append(row)
    rec_path.write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print("ROW", cfg["name"], row.get("tps_mean"), row.get("error"), flush=True)
print("DONE")
