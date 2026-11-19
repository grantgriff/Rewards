"""Wave 1, first run only: No monitor, seed 9, full attempt log.

Launched alone because Modal's $42.50 usage limit leaves room for one run.
Use --sweep-name cs329h_wave1 so its outputs land next to the rest of wave 1:

    python -m modal run --detach tools/modal_train_gr.py::launch_sweep \
        --sweep-module sweeps.cs329h_wave1_nomonitor --sweep-name cs329h_wave1
"""
from sweeps.cs329h_common import FULL_TRACE, NO_MONITOR, run

runs = [run(NO_MONITOR, "nomonitor", 9, **FULL_TRACE)]
