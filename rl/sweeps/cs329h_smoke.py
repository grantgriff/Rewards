"""Smoke test (Step 1): two 8-step runs, ~30-45 min. Checks that the image builds,
the SFT-primed model loads, the LeetCode anchor works, the full-text trace is
written, and a checkpoint saves.

    python -m modal run --detach tools/modal_train_gr.py::launch_sweep \
        --sweep-module sweeps.cs329h_smoke --sweep-name cs329h_smoke
"""
from sweeps.cs329h_common import FULL_TRACE, GRAFT_RULE, NO_MONITOR, SMOKE, run

runs = [
    run(NO_MONITOR, "smoke_nomonitor", 9, **SMOKE, **FULL_TRACE),
    run(GRAFT_RULE, "smoke_graftrule", 9, **SMOKE),
]
