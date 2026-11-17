"""Wave 2 (Step 2, after the go/no-go): seeds 15 and 16 of No monitor and GRAFT-Rule.
4 runs. They don't need the learned monitor, so launch them as soon as wave 1 looks right.

    python -m modal run --detach tools/modal_train_gr.py::launch_sweep \
        --sweep-module sweeps.cs329h_wave2 --sweep-name cs329h_wave2
"""
from sweeps.cs329h_common import GRAFT_RULE, NO_MONITOR, run

runs = [run(NO_MONITOR, "nomonitor", s) for s in (15, 16)] + \
       [run(GRAFT_RULE, "graftrule", s) for s in (15, 16)]
