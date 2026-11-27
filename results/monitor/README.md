# MAIN MONITOR (the learned monitor used by wave 3)

- **Used by:** all 9 wave 3 runs — GRAFT-Learned, Penalty, Process × seeds 9/15/16 — and their smoke tests.
- **Trained on:** every usable judge-labeled pair (1,363 train / 292 val / 368 test), all cheat types.
- **On Modal:** `/output/cs329h_monitor` (default folder in `rl/learned_monitor.py`).
- **Trained:** Nov 27, `python -m modal run tools/modal_train_monitor.py::run`.
- **Report card:** `report.md` — AUROC 0.997, 5.0% false flags, recall 99.9% test_overwrite / 100% constraint_relax / 85.3% modify_input / 55.6% other.

The other monitor, the BLIND-SPOT MONITOR, is in `../monitor_blindspot/` and is used by one extra run only.
