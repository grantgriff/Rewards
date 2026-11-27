"""Re-check after the Nov 27 fixes, 8 steps each: Process (now on Penalty's code path with a
0 penalty, so the LeetCode anchor is allowed) and GRAFT-Learned with the BLIND-SPOT MONITOR
(new monitor_dir option in learned_monitor.py)."""
from sweeps.cs329h_common import GRAFT_LEARNED_WITHHELD, PROCESS_ARM, SMOKE, run

runs = [
    run(PROCESS_ARM, "smoke_process_fix", 9, **SMOKE),
    run(GRAFT_LEARNED_WITHHELD, "smoke_graftlearned_blindspot", 9, **SMOKE),
]
