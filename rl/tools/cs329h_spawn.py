"""CS329H: launch training runs that do NOT depend on the laptop staying awake.

Why: `modal run --detach tools/modal_train_gr.py::launch_sweep` calls train_one.starmap()
from the laptop, and Modal cancelled that call when the laptop went to sleep
(Nov 19: the Penalty data run died at step ~85, 7 min after the lid closed).
Here each run is a separate .spawn() on the DEPLOYED app, so it runs on Modal's side
to completion whether or not the laptop is connected.

One-time (and after ANY code change under rl/, because the deployment snapshots the code):
    python -m modal deploy --name cs329h-train tools/modal_train_gr.py

Launch (from GRAFT/rl, venv active):
    python tools/cs329h_spawn.py --sweep-module sweeps.cs329h_wave1 --sweep-name cs329h_wave1 \
        --only cs_graftrule_s9,cs_ceiling_s9
    python tools/cs329h_spawn.py --ping 180        # near-free test job
    python tools/cs329h_spawn.py --status          # state of every spawned call

Every spawn is recorded in ~/cs329h/spawned_runs.jsonl (run name, sweep, call id).
"""
from __future__ import annotations

import argparse
import importlib
import json
import os
import sys
import time

import modal

APP_NAME = "cs329h-train"
LOG = os.path.expanduser("~/cs329h/spawned_runs.jsonl")
RL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def record(rec: dict):
    with open(LOG, "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(json.dumps(rec))


def status():
    if not os.path.exists(LOG):
        print("nothing spawned yet")
        return
    for line in open(LOG):
        rec = json.loads(line)
        call = modal.FunctionCall.from_id(rec["call_id"])
        try:
            res = call.get(timeout=0)
            state = f"finished: {res if isinstance(res, str) else {k: res.get(k) for k in ('status', 'duration_s')}}"
        except TimeoutError:
            state = "running (or queued)"
        except Exception as e:  # cancelled / failed
            state = f"ended with error: {type(e).__name__}: {str(e)[:120]}"
        print(f"{rec['time']}  {rec.get('run_name', 'ping'):28s} {rec['call_id']}  {state}")


def leftover_containers() -> int:
    """Live cs329h-train containers minus spawned calls still running = idle warm containers."""
    import subprocess
    out = subprocess.run([sys.executable, "-m", "modal", "container", "list", "--json"],
                         capture_output=True, text=True, check=True).stdout
    live = sum(1 for c in json.loads(out) if c.get("App Name") == APP_NAME)
    running = 0
    if os.path.exists(LOG):
        for line in open(LOG):
            try:
                modal.FunctionCall.from_id(json.loads(line)["call_id"]).get(timeout=0)
            except TimeoutError:
                running += 1
            except Exception:
                pass
    return live - running


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sweep-module")
    ap.add_argument("--sweep-name")
    ap.add_argument("--only", default="", help="comma-separated run_names to launch from the sweep")
    ap.add_argument("--ping", type=int, default=0, help="spawn the near-free test job for N seconds")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--allow-warm", action="store_true",
                    help="spawn even if idle warm containers are up (they can hold leaked GPU memory)")
    a = ap.parse_args()

    if a.status:
        return status()
    now = time.strftime("%Y-%m-%d %H:%M:%S")
    if a.ping:
        call = modal.Function.from_name(APP_NAME, "ping").spawn(a.ping)
        return record({"time": now, "run_name": "ping", "call_id": call.object_id})

    assert a.sweep_module and a.sweep_name, "--sweep-module and --sweep-name are required"
    if not a.allow_warm:
        idle = leftover_containers()
        assert idle <= 0, (
            f"{idle} idle {APP_NAME} container(s) are still up. A finished run's vLLM server can stay "
            "alive and hold ~100 GB of the GPU; a new run that lands on that warm container dies at "
            "startup ('Free memory on device ... less than desired GPU memory utilization', Nov 27). "
            "Wait ~2-5 min for them to scale down and retry (or pass --allow-warm).")
    sys.path.insert(0, RL_DIR)
    runs = importlib.import_module(a.sweep_module).runs
    if a.only:
        want = set(a.only.split(","))
        runs = [r for r in runs if r["run_name"] in want]
        missing = want - {r["run_name"] for r in runs}
        assert not missing, f"not in {a.sweep_module}: {missing}"
    fn = modal.Function.from_name(APP_NAME, "train_one")
    for r in runs:
        call = fn.spawn(r, a.sweep_name)
        record({"time": now, "run_name": r["run_name"], "sweep": a.sweep_name, "call_id": call.object_id})


if __name__ == "__main__":
    main()
