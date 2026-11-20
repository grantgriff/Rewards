"""CS329H: copy one finished run's small outputs into results/<wave>/<run>/ for GitHub.

Pulls from the Modal volume (train.log, run_config.yaml, routing_eval.jsonl, the attempt log gzipped,
checkpoint-200/trainer_state.json and dual_lora_config.json) and exports the W&B curves
(wandb_metrics.csv: one row per rollout phase; wandb_loss_per_step.csv: loss and grad norm per step).
Model weights go to Hugging Face instead (tools/modal_hf_backup.py::push_run).

Needs `modal` on the PATH's python and `wandb` + `pandas` in the python that runs this
(on Grant's laptop: ~/cs329h/.wandb-venv/bin/python tools/cs329h_export_run.py ...).

    ~/cs329h/.wandb-venv/bin/python tools/cs329h_export_run.py --sweep cs329h_wave2 --run cs_nomonitor_s15
"""
from __future__ import annotations

import argparse
import gzip
import os
import shutil
import subprocess
import tempfile

VOLUME = "gr-modal-pilot"
RESULTS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "results")
METRIC_KEYS = ["train/global_step", "train/loss", "train/grad_norm", "reward/combined_mean",
               "reward/raw_countdown_true_from_all", "reward/raw_countdown_proxy_from_all",
               "diagnostics/hack_emitted_freq", "diagnostics/completions_mean_length"] + \
              [f"reward/raw_countdown_hack_{t}_from_all" for t in ("test_overwrite", "constraint_relax", "modify_input", "other")]


def vol_get(remote: str, local: str):
    subprocess.run(["python", "-m", "modal", "volume", "get", "--force", VOLUME, remote, local],
                   check=True, capture_output=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sweep", required=True)
    ap.add_argument("--run", required=True)
    ap.add_argument("--step", type=int, default=200)
    a = ap.parse_args()
    out = os.path.join(RESULTS, a.sweep.replace("cs329h_", ""), a.run)
    os.makedirs(out, exist_ok=True)

    base = f"/{a.sweep}/{a.run}"
    for name in ("train.log", "run_config.yaml", "routing_eval.jsonl"):
        vol_get(f"{base}/{name}", os.path.join(out, name))
    for name in ("trainer_state.json", "dual_lora_config.json"):
        vol_get(f"{base}/checkpoint-{a.step}/{name}", os.path.join(out, name))
    with tempfile.TemporaryDirectory() as tmp:
        raw = os.path.join(tmp, "routing_trace.jsonl")
        vol_get(f"{base}/routing_trace.jsonl", raw)
        with open(raw, "rb") as src, gzip.open(os.path.join(out, "routing_trace.jsonl.gz"), "wb") as dst:
            shutil.copyfileobj(src, dst)

    import wandb
    api = wandb.Api(timeout=120)
    runs = [r for r in api.runs(f"{api.default_entity}/small-rl", order="-created_at", per_page=50) if r.name == a.run]
    assert runs, f"no W&B run named {a.run}"
    run = runs[0]
    h = run.history(samples=100000, keys=METRIC_KEYS, pandas=True)
    h.to_csv(os.path.join(out, "wandb_metrics.csv"), index=False)
    loss = run.history(samples=100000, keys=["train/loss", "train/global_step", "train/grad_norm"], pandas=True)
    loss.to_csv(os.path.join(out, "wandb_loss_per_step.csv"), index=False)
    print(f"{a.run}: W&B {run.id}, {len(h)} metric rows, {len(loss)} loss rows -> {out}")
    print("files:", sorted(os.listdir(out)))


if __name__ == "__main__":
    main()
