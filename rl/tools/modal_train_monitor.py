"""CS329H Step 5 on Modal (replaces the Colab notebook): train the learned monitor.

Runs the starter kit's train_monitor.py inside the SAME image the RL runs use, so
the monitor is fit with the same torch / transformers / encoder code that later
scores attempts inside training (learned_monitor.py). It writes the monitor
straight to /output/cs329h_monitor on the volume -- exactly where every training
container looks -- so Step 7.1's manual upload is no longer needed. It also copies
the monitor and its report card back to cs329h_starter_kit/monitor/ on the laptop.

From GRAFT/rl, with the laptop venv active:

    # 1. upload data/{attempts,pairs,judge_labels}.jsonl from the starter kit
    python -m modal run tools/modal_train_monitor.py::upload
    # 2. embed + fit Bradley-Terry + set tau + offline report (~5-15 min, ~$1)
    python -m modal run tools/modal_train_monitor.py::run

Extra arguments for train_monitor.py go in --extra, e.g. --extra "--max_length 1024".
The embeddings cache (/output/cs329h_data/embeddings.npz) is reused on reruns;
pass --fresh to recompute it.
"""
from __future__ import annotations

import os

import modal

from tools.modal_train_gr import OUTPUT_REMOTE, REPO_REMOTE, image, vol

_HERE = os.path.dirname(os.path.abspath(__file__))
# Working copy next to the GRAFT clone (~/cs329h/cs329h_starter_kit) if present,
# else the copy committed inside the repo (GRAFT/cs329h_starter_kit). CS329H_KIT overrides.
# Inside the Modal container neither exists (this module is re-imported there), so fall
# back to /kit, where the image puts train_monitor.py; local paths are only read on the laptop.
KIT_LOCAL = os.environ.get("CS329H_KIT") or next(
    (p for p in (os.path.join(_HERE, "..", "..", "..", "cs329h_starter_kit"),
                 os.path.join(_HERE, "..", "..", "cs329h_starter_kit"))
     if os.path.isdir(p)), "/kit")
KIT_LOCAL = os.path.abspath(KIT_LOCAL)
DATA_REMOTE = f"{OUTPUT_REMOTE}/cs329h_data"
MONITOR_REMOTE = f"{OUTPUT_REMOTE}/cs329h_monitor"
DATA_FILES = ("attempts.jsonl", "pairs.jsonl", "judge_labels.jsonl")
OUT_FILES = ("monitor.json", "monitor.npz", "report.json", "report.md", "sanity_scores.jsonl")

app = modal.App("cs329h-train-monitor")
monitor_image = image.add_local_file(os.path.join(KIT_LOCAL, "train_monitor.py"), "/kit/train_monitor.py")


@app.function(image=monitor_image, gpu="H200", volumes={OUTPUT_REMOTE: vol}, timeout=60 * 60)
def train(extra: str = "", fresh: bool = False, out_name: str = "cs329h_monitor") -> dict:
    import runpy
    import shlex
    import sys

    vol.reload()
    missing = [f for f in DATA_FILES if not os.path.isfile(f"{DATA_REMOTE}/{f}")]
    assert not missing, f"missing on the volume under /cs329h_data: {missing} -- run ::upload first"
    cache = f"{DATA_REMOTE}/embeddings.npz"
    if fresh and os.path.exists(cache):
        os.remove(cache)
    # out_name lets a second monitor (e.g. the withheld-hack one) live beside the main one
    # without touching /output/cs329h_monitor, which every GRAFT-Learned/Penalty/Process run reads.
    out_remote = f"{OUTPUT_REMOTE}/{out_name}"
    os.makedirs(out_remote, exist_ok=True)

    # Use the repo's monitor_text.py: the same file learned_monitor.py imports during RL.
    os.chdir(REPO_REMOTE)
    sys.path.insert(0, REPO_REMOTE)
    sys.argv = ["train_monitor.py", "--data", DATA_REMOTE, "--out", out_remote, *shlex.split(extra)]
    runpy.run_path("/kit/train_monitor.py", run_name="__main__")
    vol.commit()
    return {f: open(f"{out_remote}/{f}", "rb").read()
            for f in OUT_FILES if os.path.isfile(f"{out_remote}/{f}")}


@app.local_entrypoint()
def upload(data_dir: str = os.path.join(KIT_LOCAL, "data")):
    missing = [f for f in DATA_FILES if not os.path.isfile(os.path.join(data_dir, f))]
    assert not missing, f"missing in {data_dir}: {missing} (Steps 3-4 make them)"
    with vol.batch_upload(force=True) as batch:
        for f in DATA_FILES:
            batch.put_file(os.path.join(data_dir, f), f"/cs329h_data/{f}")
    print(f"uploaded {', '.join(DATA_FILES)} from {data_dir} to /cs329h_data")


@app.local_entrypoint()
def run(extra: str = "", fresh: bool = False, out_name: str = "cs329h_monitor", out_dir: str = ""):
    out_dir = out_dir or os.path.join(KIT_LOCAL, "monitor" if out_name == "cs329h_monitor" else out_name)
    files = train.remote(extra=extra, fresh=fresh, out_name=out_name)
    os.makedirs(out_dir, exist_ok=True)
    for name, blob in files.items():
        with open(os.path.join(out_dir, name), "wb") as fh:
            fh.write(blob)
    print(f"\nsaved {sorted(files)} to {out_dir} (and to /{out_name} on the volume)\n")
    if "report.md" in files:
        print(files["report.md"].decode())
