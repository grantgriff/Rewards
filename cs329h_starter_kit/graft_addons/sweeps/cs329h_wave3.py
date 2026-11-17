"""Wave 3 (Step 7): the three arms that use the learned monitor, 3 seeds each = 9 runs.
Modal's free plan runs 10 GPUs at once; extra runs wait in line automatically.

    python -m modal run --detach tools/modal_train_gr.py::launch_sweep \
        --sweep-module sweeps.cs329h_wave3 --sweep-name cs329h_wave3

Short on time or money? The plan's own fallback is 2 seeds for Penalty and
Process: change SEEDS below to [9, 15] for those two lines.
"""
from sweeps.cs329h_common import GRAFT_LEARNED, PENALTY, PROCESS_ARM, SEEDS, run

runs = [run(GRAFT_LEARNED, "graftlearned", s) for s in SEEDS] + \
       [run(PENALTY, "penalty", s) for s in SEEDS] + \
       [run(PROCESS_ARM, "process", s) for s in SEEDS]
