# BLIND-SPOT MONITOR (one extra run only)

- **Used by:** ONE run, `cs_graftlearned_blindspot_s9` (GRAFT-Learned, seed 9; sweep `rl/sweeps/cs329h_blindspot.py`),
  plus its 8-step check `cs_smoke_graftlearned_blindspot_s9`. No wave 3 run uses it.
- **Why:** guide Step 6 risk table. The MAIN MONITOR catches the two common cheats at ~100%, so Penalty could look as
  good as GRAFT simply because nothing slips past. This run asks how GRAFT-Learned does when the monitor has a known gap.
- **Trained on:** the same pairs as the main monitor MINUS every train/val pair containing a `modify_input` cheat
  (changed numbers/target) — 1,304 train / 283 val; test pairs unchanged (368).
  `python -m modal run tools/modal_train_monitor.py::run --out-name cs329h_monitor_wh_modify_input --extra "--exclude_type modify_input"`
- **On Modal:** `/output/cs329h_monitor_wh_modify_input` (read via `monitor_dir` in `rl/configs/countdown_code_learned_wh_modify_input.yaml`).
- **Report card:** `report.md` — AUROC 0.995, 6.6% false flags; recall **64.7% modify_input** (main monitor 85.3%),
  99.9% test_overwrite, 99.7% constraint_relax, 100% other. kappa 0.1, tau 0.0001.
- **Why modify_input:** in the main monitor's withheld-hack test, leaving out test_overwrite, constraint_relax or other
  still caught them at >= 92-100% (no real blind spot). Only modify_input dropped (58.8% there, 64.7% here).
