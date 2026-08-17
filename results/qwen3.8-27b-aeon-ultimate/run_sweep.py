#!/usr/bin/env python3
"""Aeon Ultimate Qwen3.8 MTP + llama-bench sweep on Quadro RTX 6000 Turing."""
from __future__ import annotations

import json
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(r"C:/Users/Vic/turing-rtx-6000-results/results/qwen3.8-27b-aeon-ultimate")
LLAMA_DIR = Path(r"C:/Users/Vic/llama-cpp-mtp/build/bin/Release")
BENCH = LLAMA_DIR / "llama-bench.exe"
SERVER = LLAMA_DIR / "llama-server.exe"
PORT = 8085
ALIAS = "qwen38-aeon-ult"
HEALTH = f"http://127.0.0.1:{PORT}/health"
CHAT = f"http://127.0.0.1:{PORT}/v1/chat/completions"
COMP = f"http://127.0.0.1:{PORT}/v1/completions"

Q4 = Path(r"F:/qwen38-27b-aeon/gguf/bake/Qwen3.8-27B-AEON-ULTIMATE-UNCENSORED-Q4_K_M.gguf")
Q5 = Path(r"F:/qwen38-27b-aeon/gguf/bake/Qwen3.8-27B-AEON-ULTIMATE-UNCENSORED-Q5_K_M.gguf")
MTP_Q4 = Path(r"F:/qwen38-27b-aeon/gguf/mtp-Qwen3.8-27B-AEON-ULTIMATE-UNCENSORED-Q4_0.gguf")
MTP_Q8 = Path(r"F:/qwen38-27b-aeon/gguf/mtp-Qwen3.8-27B-AEON-ULTIMATE-UNCENSORED-Q8_0.gguf")

PROMPT = "Explain how speculative decoding works in llama.cpp in four short paragraphs."


def gpu() -> str:
    try:
        return subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.used,memory.free,utilization.gpu", "--format=csv,noheader,nounits"],
            text=True, timeout=10,
        ).strip()
    except Exception as e:
        return f"err {e}"


def kill_server() -> None:
    # Win32 TerminateProcess by image via powershell CIM is still taskkill-ish.
    # Use netstat PID + ctypes.
    import ctypes
    out = subprocess.check_output(["netstat", "-ano"], text=True, errors="replace")
    pids = set()
    for line in out.splitlines():
        if f":{PORT}" in line and "LISTENING" in line:
            pids.add(int(line.split()[-1]))
    kernel = ctypes.windll.kernel32  # type: ignore[attr-defined]
    for pid in pids:
        h = kernel.OpenProcess(1, False, pid)
        if h:
            kernel.TerminateProcess(h, 1)
            kernel.CloseHandle(h)
    time.sleep(3)


def wait_health(timeout_s: float = 240) -> bool:
    end = time.time() + timeout_s
    while time.time() < end:
        try:
            with urllib.request.urlopen(HEALTH, timeout=3) as r:
                if b"ok" in r.read().lower():
                    return True
        except Exception:
            pass
        time.sleep(2)
    return False


def start_server(model: Path, extra: list[str], ctx: int = 8192) -> subprocess.Popen:
    kill_server()
    cmd = [
        str(SERVER),
        "-m", str(model),
        "-a", ALIAS,
        "--host", "127.0.0.1", "--port", str(PORT),
        "-ngl", "99", "-fa", "on",
        "-c", str(ctx), "-np", "1", "-b", "512", "-ub", "512",
        "-ctk", "q4_0", "-ctv", "q4_0",
        "--jinja", "--reasoning", "off",
        *extra,
    ]
    log = ROOT / "server.log"
    lf = log.open("w", encoding="utf-8")
    p = subprocess.Popen(cmd, cwd=str(LLAMA_DIR), stdout=lf, stderr=subprocess.STDOUT)
    return p


def chat_once(max_tokens: int = 192) -> dict:
    body = {
        "model": ALIAS,
        "max_tokens": max_tokens,
        "temperature": 0.0,
        "messages": [{"role": "user", "content": PROMPT}],
    }
    req = urllib.request.Request(
        CHAT, data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"}, method="POST",
    )
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=180) as r:
        data = json.loads(r.read().decode())
    wall = time.time() - t0
    usage = data.get("usage") or {}
    timings = data.get("timings") or {}
    choice = (data.get("choices") or [{}])[0]
    msg = (choice.get("message") or {})
    text = msg.get("content") or choice.get("text") or ""
    n = usage.get("completion_tokens") or timings.get("predicted_n") or 0
    tps = timings.get("predicted_per_second")
    if not tps and n and wall:
        tps = n / wall
    return {
        "wall_s": round(wall, 3),
        "completion_tokens": n,
        "prompt_tokens": usage.get("prompt_tokens"),
        "predicted_per_second": tps,
        "prompt_per_second": timings.get("prompt_per_second"),
        "timings": timings,
        "text_head": (text or "")[:180],
        "gpu": gpu(),
    }


def llama_bench(model: Path, tag: str) -> None:
    out = ROOT / f"llama-bench-{tag}.md"
    cmd = [
        str(BENCH), "-m", str(model),
        "-ngl", "99", "-fa", "1",
        "-p", "512", "-n", "128",
        "-r", "3", "-o", "md",
    ]
    print("BENCH", tag, flush=True)
    p = subprocess.run(cmd, cwd=str(LLAMA_DIR), capture_output=True, text=True, timeout=900)
    out.write_text((p.stdout or "") + "\n" + (p.stderr or ""), encoding="utf-8")
    print(p.stdout[-1500:] if p.stdout else p.stderr[-800:], flush=True)


def main() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    rec: dict = {"gpu": "Quadro RTX 6000 Turing SM75 24GB", "date": time.strftime("%Y-%m-%d"), "rows": []}

    llama_bench(Q4, "q4km")
    llama_bench(Q5, "q5km")

    configs = [
        {"name": "q4_none", "model": Q4, "extra": ["--spec-type", "none"]},
        {"name": "q4_mtp_n1", "model": Q4, "extra": ["--spec-type", "draft-mtp", "--spec-draft-n-max", "1"]},
        {"name": "q4_mtp_n2", "model": Q4, "extra": ["--spec-type", "draft-mtp", "--spec-draft-n-max", "2"]},
        {"name": "q4_mtp_n3", "model": Q4, "extra": ["--spec-type", "draft-mtp", "--spec-draft-n-max", "3"]},
        {"name": "q4_mtp_n4", "model": Q4, "extra": ["--spec-type", "draft-mtp", "--spec-draft-n-max", "4"]},
        {"name": "q4_mtp_n3_p70", "model": Q4, "extra": ["--spec-type", "draft-mtp", "--spec-draft-n-max", "3", "--spec-draft-p-min", "0.70"]},
        {"name": "q4_plus_md_q4_n3", "model": Q4, "extra": ["--spec-type", "draft-mtp", "-md", str(MTP_Q4), "--spec-draft-n-max", "3"]},
        {"name": "q5_none", "model": Q5, "extra": ["--spec-type", "none"]},
        {"name": "q5_mtp_n2", "model": Q5, "extra": ["--spec-type", "draft-mtp", "--spec-draft-n-max", "2"]},
        {"name": "q5_mtp_n3", "model": Q5, "extra": ["--spec-type", "draft-mtp", "--spec-draft-n-max", "3"]},
    ]

    for cfg in configs:
        row = {"name": cfg["name"], "ok": False}
        print("SERVE", cfg["name"], "gpu", gpu(), flush=True)
        try:
            p = start_server(cfg["model"], cfg["extra"], ctx=8192)
            if not wait_health(300):
                row["error"] = "health_timeout"
                rec["rows"].append(row)
                kill_server()
                continue
            row["gpu_after_load"] = gpu()
            chat_once(64)  # warmup
            samples = [chat_once(192) for _ in range(2)]
            row["samples"] = samples
            tps = [s.get("predicted_per_second") or 0 for s in samples]
            row["tps_mean"] = sum(tps) / len(tps) if tps else None
            row["ok"] = True
        except Exception as e:
            row["error"] = f"{type(e).__name__}: {e}"
        finally:
            kill_server()
        rec["rows"].append(row)
        (ROOT / "mtp_sweep.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
        print("ROW", cfg["name"], row.get("tps_mean"), row.get("error"), flush=True)

    (ROOT / "mtp_sweep.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print("DONE", ROOT)


if __name__ == "__main__":
    main()
