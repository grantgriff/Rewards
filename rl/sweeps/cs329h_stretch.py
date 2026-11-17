"""Stretch run (optional): GRAFT-Learned with tau set to flag 15% of honest attempts.

    python -m modal run --detach tools/modal_train_gr.py::launch_sweep \
        --sweep-module sweeps.cs329h_stretch --sweep-name cs329h_stretch
"""
from sweeps.cs329h_common import GRAFT_LEARNED, LEARNED_TAU15, run

runs = [run({**GRAFT_LEARNED, "config": LEARNED_TAU15}, "graftlearned_tau15", 9)]
