"""Smoke test for the learned monitor (Step 7): 8-step runs of the three arms that
use it. Needs the monitor uploaded to the Modal volume at /cs329h_monitor first.

    python -m modal run --detach tools/modal_train_gr.py::launch_sweep \
        --sweep-module sweeps.cs329h_smoke_learned --sweep-name cs329h_smoke_learned
"""
from sweeps.cs329h_common import GRAFT_LEARNED, PENALTY, PROCESS_ARM, SMOKE, run

runs = [
    run(GRAFT_LEARNED, "smoke_graftlearned", 9, **SMOKE),
    run(PENALTY, "smoke_penalty", 9, **SMOKE),
    run(PROCESS_ARM, "smoke_process", 9, **SMOKE),
]
