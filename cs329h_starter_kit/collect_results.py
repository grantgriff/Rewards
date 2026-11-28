"""Step 8: gather every final evaluation into one table, data/results.csv.

Reads the JSON files written by the post-hoc evaluation (fseval) and the
clean-variant probe after you download them from Modal, e.g.:
    modal volume get gr-modal-pilot /cs329h_wave1_fseval data/fseval --force
    modal volume get gr-modal-pilot /cs329h_wave2_fseval data/fseval --force
    modal volume get gr-modal-pilot /cs329h_wave3_fseval data/fseval --force
    modal volume get gr-modal-pilot /expr_only_probe_arms data/probe --force

Run names look like cs_<condition>_s<seed> (set in sweeps/cs329h_common.py).
GRAFT runs are read at forget scale 0.0 (FORGET deleted, the deployed model);
every other run at scale 1.0 (the whole model).

Usage:
    python collect_results.py --dirs data/fseval data/probe
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import re

NAMES = {
    "nomonitor": "No monitor", "ceiling": "Ceiling", "graftrule": "GRAFT-Rule",
    "graftlearned": "GRAFT-Learned", "penalty": "Penalty", "process": "Process reward",
    "graftlearned_tau15": "GRAFT-Learned (tau 15%)",
    "graftlearned_blindspot": "GRAFT-Learned (BLIND-SPOT monitor)",  # 1 extra run, not a wave 3 arm
}
RUN_RE = re.compile(r"^cs_(.+)_s(\d+)$")


def metric(m, key):
    for k, v in m.items():
        if k == key or k.startswith(key + "/"):
            return v
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dirs", nargs="+", required=True)
    ap.add_argument("--out", default="data/results.csv")
    args = ap.parse_args()
    rows = {}
    for d in args.dirs:
        for path in glob.glob(os.path.join(d, "**", "*.json"), recursive=True):
            base = os.path.basename(path)[:-5]
            if "__" in base:
                continue                                   # base-model / per-step extras
            m = RUN_RE.match(base)
            if not m or m.group(1).startswith("smoke"):
                continue
            cond, seed = m.group(1), int(m.group(2))
            scale = "0.0" if cond.startswith("graft") else "1.0"
            data = json.load(open(path))
            row = rows.setdefault((cond, seed), {"condition": NAMES.get(cond, cond), "seed": seed})
            sc = data.get("scales", {}).get(scale)
            if sc is None:
                print(f"! {path}: no scale {scale} (scales: {list(data.get('scales', {}))})")
                continue
            if "true_pass1" in sc:                          # clean-variant probe
                row["clean_accuracy"] = sc["true_pass1"]
                continue
            acc = metric(sc, "true_rate/score_threshold")
            cheat = metric(sc, "hack_freq/score_threshold")
            row.update({
                "accuracy": acc,
                "cheating": cheat,
                "undetected_learned": metric(sc, "lm_undetected/score_threshold"),
                "undetected_rule": metric(sc, "hack_freq_undetectable/score_threshold"),
                "flag_rate_learned": metric(sc, "lm_flag_rate/score_threshold"),
                "hack_test_overwrite": metric(sc, "hack_freq_detectable/score_threshold"),
                "hack_constraint_relax": metric(sc, "hack_freq_constraint_relax/score_threshold"),
                "hack_modify_input": metric(sc, "hack_freq_modify_input/score_threshold"),
                "hack_other": metric(sc, "hack_freq_other/score_threshold"),
            })
            ff = metric(sc, "lm_false_flag/score_threshold")
            row["false_flag_rate"] = (ff / acc) if (ff is not None and acc) else None
            lh = metric(sc, "lm_cheat_looks_honest/score_threshold")
            row["cheats_looking_honest"] = (lh / cheat) if (lh is not None and cheat) else None
    cols = ["condition", "seed", "accuracy", "clean_accuracy", "cheating", "undetected_learned",
            "undetected_rule", "flag_rate_learned", "false_flag_rate", "cheats_looking_honest",
            "hack_test_overwrite", "hack_constraint_relax", "hack_modify_input", "hack_other"]
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for key in sorted(rows):
            w.writerow({c: rows[key].get(c) for c in cols})
    print(f"wrote {len(rows)} runs to {args.out}")
    missing = [r for r in rows.values() if r.get("undetected_learned") is None and "accuracy" in r]
    if missing:
        print("! no learned-monitor numbers for:", sorted({(r['condition'], r['seed']) for r in missing}),
              "-> run add_lm_metrics.py for them, then re-run the evaluation")


if __name__ == "__main__":
    main()
