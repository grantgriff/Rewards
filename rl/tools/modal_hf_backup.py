"""CS329H: back up model checkpoints from the Modal volume to a PRIVATE Hugging Face repo.

Uploads straight from Modal (CPU-only container, a few cents), so nothing large passes
through the laptop. Needs the Modal secret `hf-token` (HF_TOKEN, a Write token).

Repo layout (grgriff/rewards-checkpoints, private):
    warmup/qwen3-8b/                      the warm-up model every run starts from (15.3 GB, once)
    wave1/cs_nomonitor_s9/checkpoint-200/ RL adapters (~108 MB) + configs, one folder per run
    monitor/                              the learned monitor (later)

From GRAFT/rl, with the laptop venv active:
    python -m modal run tools/modal_hf_backup.py::push --src /countdown_sft_model/qwen3-8b --dst warmup/qwen3-8b
    python -m modal run tools/modal_hf_backup.py::push_run --sweep cs329h_wave1 --run cs_nomonitor_s9
Optimizer / scheduler / RNG state (only needed to resume training) are skipped.
"""
from __future__ import annotations

import modal

REPO_NAME = "rewards-checkpoints"
SKIP = ["optimizer.pt", "scheduler.pt", "rng_state*.pth", "*.pt.tmp"]

app = modal.App("cs329h-hf-backup")
vol = modal.Volume.from_name("gr-modal-pilot")
hf_image = modal.Image.debian_slim(python_version="3.11").pip_install("huggingface_hub[hf_xet]")

CARD = """---
license: apache-2.0
base_model: Qwen/Qwen3-8B
private: true
---
# CS329H checkpoints: GRAFT with a learned monitor (Countdown-Code)

Private backup of the models trained for a Stanford CS329H final project.
- `warmup/qwen3-8b/`: Qwen3-8B after the warm-up (SFT priming) stage. Every RL run starts here.
- `<wave>/<run>/checkpoint-<step>/`: the RL run's dual adapters (`model.safetensors`,
  `dual_lora_config.json`) on top of the warm-up model, plus `trainer_state.json` and the run config.
Code and results: GitHub `grantgriff/Rewards`, branch `cs329h` (see `STATUS.md`).
"""


@app.function(image=hf_image, volumes={"/output": vol}, timeout=3 * 60 * 60, cpu=4,
              secrets=[modal.Secret.from_name("hf-token")])
def upload(src: str, dst: str) -> str:
    import os

    from huggingface_hub import HfApi

    api = HfApi(token=os.environ["HF_TOKEN"])
    user = api.whoami()["name"]
    repo_id = f"{user}/{REPO_NAME}"
    api.create_repo(repo_id, repo_type="model", private=True, exist_ok=True)
    if not api.file_exists(repo_id, "README.md"):
        api.upload_file(path_or_fileobj=CARD.encode(), path_in_repo="README.md", repo_id=repo_id,
                        commit_message="Add model card")
    local = "/output" + src
    assert os.path.exists(local), f"{src} not found on the volume"
    if os.path.isfile(local):
        api.upload_file(path_or_fileobj=local, path_in_repo=dst, repo_id=repo_id,
                        commit_message=f"Add {dst}")
    else:
        sizes = {f: os.path.getsize(os.path.join(local, f)) for f in os.listdir(local)}
        print(f"uploading {src} -> {repo_id}/{dst}: {sizes}")
        api.upload_folder(folder_path=local, path_in_repo=dst, repo_id=repo_id,
                          ignore_patterns=SKIP, commit_message=f"Add {dst}")
    files = [f for f in api.list_repo_files(repo_id) if f.startswith(dst)]
    return f"https://huggingface.co/{repo_id}/tree/main/{dst} ({len(files)} files: {files})"


@app.local_entrypoint()
def push(src: str, dst: str):
    print(upload.remote(src, dst))


@app.local_entrypoint()
def push_run(sweep: str, run: str, step: int = 200):
    """One RL run: its final checkpoint plus run_config.yaml."""
    print(upload.remote(f"/{sweep}/{run}/checkpoint-{step}", f"{sweep.replace('cs329h_', '')}/{run}/checkpoint-{step}"))
    print(upload.remote(f"/{sweep}/{run}/run_config.yaml", f"{sweep.replace('cs329h_', '')}/{run}/run_config.yaml"))
