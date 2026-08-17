#!/usr/bin/env python3
"""Find fastest Qwen3.8-27B config on Turing 24GB. HTTP predicted_per_second."""
from __future__ import annotations

import importlib.util
import json
import time
from pathlib import Path

AEON = Path(r"C:/Users/Vic/turing-rtx-6000-results/results/qwen3.8-27b-aeon-ultimate/run_sweep.py")
spec = importlib.util.spec_from_file_location("aeon_sweep", AEON)
sw = importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(sw)

ROOT = Path(r"C:/Users/Vic/turing-rtx-6000-results/results/qwen3.8-27b")
Q4 = Path(r"F:/qwen38-27b-gguf/Qwen3.8-27B-Q4_K_M.gguf")
Q2 = Path(r"F:/qwen38-27b-gguf/Qwen3.8-27B-Q2_K.gguf")
DS = Path(r"V:/qwen38-27b-mtp/Qwen3.8-27B-DSpark-F16.gguf")
sw.ROOT = ROOT
sw.ALIAS = "qwen38-fast"

OUT = ROOT / "fastest_sweep.json"

cfgs = [
    {"name": "q2_none", "model": Q2, "extra": ["--spec-type", "none"]},
    {"name": "q2_mtp_n2", "model": Q2, "extra": ["--spec-type", "draft-mtp", "--spec-draft-n-max", "2"]},
    {"name": "q2_mtp_n1", "model": Q2, "extra": ["--spec-type", "draft-mtp", "--spec-draft-n-max", "1"]},
    {"name": "q4_dspark_n7", "model": Q4, "extra": ["--spec-type", "draft-dspark", "-md", str(DS), "--spec-draft-n-max", "7", "-ngld", "99"]},
    {"name": "q2_dspark_n7", "model": Q2, "extra": ["--spec-type", "draft-dspark", "-md", str(DS), "--spec-draft-n-max", "7", "-ngld", "99"]},
    {"name": "q4_dsparkq4_n4", "model": Q4, "extra": ["--spec-type", "draft-dspark", "-md", str(Path(r"V:/qwen38-27b-mtp/Qwen3.8-27B-DSpark-Q4_0.gguf")), "--spec-draft-n-max", "4", "-ngld", "99"]},
]


def main() -> None:
    rec = {"date": time.strftime("%Y-%m-%d"), "gpu": sw.gpu(), "rows": []}
    if OUT.exists():
        rec = json.loads(OUT.read_text(encoding="utf-8"))
    done = {r["name"] for r in rec.get("rows", []) if r.get("ok") or r.get("error")}
    for cfg in cfgs:
        if cfg["name"] in done:
            print("skip", cfg["name"], flush=True)
            continue
        row = {"name": cfg["name"], "ok": False}
        print("SERVE", cfg["name"], flush=True)
        try:
            sw.start_server(cfg["model"], cfg["extra"], ctx=8192)
            if not sw.wait_health(300):
                log = (ROOT / "server.log").read_text(encoding="utf-8", errors="replace")[-2500:]
                row["error"] = "health_timeout"
                row["log_tail"] = log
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
            try:
                row["log_tail"] = (ROOT / "server.log").read_text(encoding="utf-8", errors="replace")[-2000:]
            except Exception:
                pass
        finally:
            sw.kill_server()
        rec.setdefault("rows", []).append(row)
        OUT.write_text(json.dumps(rec, indent=2), encoding="utf-8")
        print("ROW", cfg["name"], row.get("tps_mean"), row.get("error"), flush=True)
    print("DONE")


if __name__ == "__main__":
    main()
