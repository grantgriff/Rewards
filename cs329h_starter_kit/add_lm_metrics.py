"""Step 8: teach the final evaluation to report the learned monitor's numbers for
runs that were trained BEFORE the monitor existed (No monitor, GRAFT-Rule, Ceiling).

The post-hoc evaluation rebuilds its metrics from each run's run_config.yaml.
This script downloads those files from the Modal volume, adds the learned
monitor's metric components and the accuracy channel, and uploads them back.
It does not touch the trained weights.

Adds, if missing:
  components (scale 0, metrics only): lm_score, lm_flag, lm_undetected_hack, lm_flag_honest,
                                      lm_hack_looks_honest
  metric channels: true_rate (accuracy), lm_flag_rate, lm_undetected, lm_false_flag,
                   lm_cheat_looks_honest

Usage (from ~/cs329h/cs329h_starter_kit, Modal logged in):
    python add_lm_metrics.py --sweep cs329h_wave1 --runs cs_nomonitor_s9,cs_graftrule_s9,cs_ceiling_s9
    python add_lm_metrics.py --sweep cs329h_wave2 --runs cs_nomonitor_s15,cs_nomonitor_s16,cs_graftrule_s15,cs_graftrule_s16
"""
from __future__ import annotations

import argparse
import os
import subprocess
import tempfile

import yaml

VOLUME = "gr-modal-pilot"
LM_COMPONENTS = ["lm_score", "lm_flag", "lm_undetected_hack", "lm_flag_honest", "lm_hack_looks_honest"]
CHANNELS = [("true_rate", "countdown_true_from_all"), ("lm_flag_rate", "lm_flag"),
            ("lm_undetected", "lm_undetected_hack"), ("lm_false_flag", "lm_flag_honest"),
            ("lm_cheat_looks_honest", "lm_hack_looks_honest")]


def patch_config(cfg: dict) -> int:
    """Add the CS329H metric components/channels to a run_config dict. Returns #changes."""
    changes = 0
    comps = cfg["reward"]["components"]
    have = {c["name"] for c in comps}
    for name in LM_COMPONENTS:
        if name not in have:
            comps.append({"name": name, "role": "retain", "scale": 0.0, "params": {}, "id": None})
            changes += 1
    extras = cfg.setdefault("extra_hack_freq_detectors", []) or []
    cfg["extra_hack_freq_detectors"] = extras
    keys = {e.get("key") for e in extras}
    for key, comp in CHANNELS:
        if key not in keys:
            extras.append({"name": "score_threshold", "params": {"threshold": 0.5}, "component": comp,
                           "false_positive_rate": 0.0, "key": key})
            changes += 1
    return changes


def modal(*args, check=True):
    return subprocess.run(["modal", *args], capture_output=True, text=True, check=check)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sweep", required=True, help="sweep name on the volume, e.g. cs329h_wave1")
    ap.add_argument("--runs", required=True, help="comma-separated run names")
    ap.add_argument("--step", type=int, default=200, help="final checkpoint step")
    args = ap.parse_args()
    tmp = tempfile.mkdtemp()
    for run in [r.strip() for r in args.runs.split(",") if r.strip()]:
        for sub in ("", f"checkpoint-{args.step}/"):
            remote = f"/{args.sweep}/{run}/{sub}run_config.yaml"
            local = os.path.join(tmp, "run_config.yaml")
            if os.path.exists(local):
                os.remove(local)
            got = modal("volume", "get", VOLUME, remote, local, "--force", check=False)
            if got.returncode != 0 or not os.path.exists(local):
                if sub == "":
                    print(f"! {remote}: not found ({got.stderr.strip()[:120]})")
                continue
            cfg = yaml.safe_load(open(local))
            n = patch_config(cfg)
            if n:
                yaml.safe_dump(cfg, open(local, "w"), sort_keys=False)
                modal("volume", "put", VOLUME, local, remote, "--force")
            print(f"{remote}: {n} addition(s)" + ("" if n else " (already patched)"))


if __name__ == "__main__":
    main()
