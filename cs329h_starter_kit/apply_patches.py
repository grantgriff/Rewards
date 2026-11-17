"""Step 1: add the CS329H pieces to your copy of the GRAFT repo. Safe to run twice.

What it changes (all inside GRAFT/rl/):
  1. Copies in monitor_text.py and learned_monitor.py (the learned monitor),
     4 configs (configs/countdown_code_{learned,learned_tau15,process,ceiling}.yaml)
     and 7 sweep files (sweeps/cs329h_*.py).
  2. rewards.py: one line at the end so configs can use lm_score / lm_flag /
     lm_undetected_hack.
  3. train.py: the training trace keeps the FULL prompt and attempt text instead
     of cutting it at 400 characters (the monitor's training data comes from it).
  4. tools/modal_train_gr.py: asks Modal for 16 CPU cores per run instead of 64.
     The file's own comment measured the same grading speed at 8 cores, and
     CPU cores are billed by the second, so this saves roughly $2 per run-hour.

Usage (from ~/cs329h/cs329h_starter_kit):
    python apply_patches.py                 # assumes the repo is at ../GRAFT
    python apply_patches.py --graft ~/cs329h/GRAFT
"""
from __future__ import annotations

import argparse
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))

REWARDS_HOOK = (
    "\n\n# --- CS329H learned monitor (added by cs329h_starter_kit/apply_patches.py) ---\n"
    "from learned_monitor import LM_REGISTRY as _CS329H_LM_REGISTRY  # noqa: E402\n"
    "REWARD_REGISTRY.update(_CS329H_LM_REGISTRY)\n"
)
TRACE_EDITS = [
    ('"prompt": prompt_text[j][:400],', '"prompt": prompt_text[j],'),
    ('"completion": comp_text[j][:400],', '"completion": comp_text[j],'),
]
CPU_EDITS = [("    cpu=64,\n", "    cpu=16,  # CS329H: was 64; same grading speed, lower bill\n"),
             ("    cpu=64,   # same grading-starvation fix", "    cpu=16,   # CS329H (was 64): same grading-starvation fix")]


def edit(path, pairs, label):
    text = open(path).read()
    changed = 0
    for old, new in pairs:
        if new in text:
            continue                      # already patched
        if old not in text:
            print(f"  ! {label}: could not find {old.strip()!r}; the repo may have changed. Ask Claude Code to help.")
            continue
        text = text.replace(old, new)
        changed += 1
    open(path, "w").write(text)
    print(f"  {label}: {changed} change(s)" + ("" if changed else " (already done)"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--graft", default=os.path.join(HERE, "..", "GRAFT"))
    args = ap.parse_args()
    rl = os.path.join(os.path.abspath(os.path.expanduser(args.graft)), "rl")
    assert os.path.isfile(os.path.join(rl, "train.py")), f"no GRAFT/rl/train.py under {args.graft}"
    print(f"patching {rl}")

    shutil.copy(os.path.join(HERE, "monitor_text.py"), rl)
    shutil.copy(os.path.join(HERE, "graft_addons", "learned_monitor.py"), rl)
    for sub in ("configs", "sweeps"):
        src = os.path.join(HERE, "graft_addons", sub)
        for name in sorted(os.listdir(src)):
            shutil.copy(os.path.join(src, name), os.path.join(rl, sub, name))
            print(f"  copied {sub}/{name}")

    rewards = os.path.join(rl, "rewards.py")
    if "CS329H learned monitor" not in open(rewards).read():
        with open(rewards, "a") as f:
            f.write(REWARDS_HOOK)
        print("  rewards.py: registered lm_score / lm_flag / lm_undetected_hack")
    else:
        print("  rewards.py: already registered")

    edit(os.path.join(rl, "train.py"), TRACE_EDITS, "train.py full-text trace")
    edit(os.path.join(rl, "tools", "modal_train_gr.py"), CPU_EDITS, "modal_train_gr.py CPU request")
    print("done. Next: Step 1's smoke test.")


if __name__ == "__main__":
    main()
