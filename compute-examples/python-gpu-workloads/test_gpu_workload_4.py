"""
test_gpu_workload_4.py  —  Small model training benchmark + GitLab Model Registry upload

Trains a GPT-style transformer on synthetic data for 500 steps,
then saves the checkpoint and uploads it to the GitLab Model Registry.

Required env vars:
  DISPERSED_PUBLIC_KEY -- Dispersed API public key
  DISPERSED_SECRET_KEY -- Dispersed API secret key

Optional env vars (for GitLab Model Registry upload):
  GITLAB_TOKEN      -- Personal Access Token with api scope (write:packages, write:model_registry)
  GITLAB_PROJECT_ID -- Numeric GitLab project ID (required when GITLAB_TOKEN is set)

Usage:
    python3 test_gpu_workload_4.py [--job-file PATH] [--no-stop] [--private-key PATH] [--setup-timeout SECONDS]
"""

import json
import os
import re
import subprocess
import tempfile
import time
from pathlib import Path

import requests

from workload_runner import run_persistent_workload

BENCHMARK_CODE_TEMPLATE = """\
import torch, time, sys, os, json
import torch.nn as nn
import torch.nn.functional as F

print("=" * 64)
print("GPU Training Benchmark -- Small GPT-style Transformer")
print("=" * 64)

if not torch.cuda.is_available():
    print("ERROR: CUDA not available", file=sys.stderr)
    sys.exit(1)

device = torch.device("cuda:0")
props  = torch.cuda.get_device_properties(device)
GPU_NAME = props.name
print(f"Device  : {GPU_NAME}")
print(f"VRAM    : {props.total_memory / 1024**3:.1f} GB")
print(f"CUDA    : {torch.version.cuda}")
print(f"PyTorch : {torch.__version__}")
print()

VOCAB   = 32768
SEQ_LEN = 512
BATCH   = 16
D_MODEL = 512
HEADS   = 8
LAYERS  = 6
D_FF    = D_MODEL * 4
STEPS   = 500
LR      = 3e-4

print(f"Model   : {LAYERS}L  d={D_MODEL}  heads={HEADS}  seq={SEQ_LEN}  vocab={VOCAB}")
print(f"Batch   : {BATCH}  Steps: {STEPS}  LR: {LR}")
print()

class GPTBlock(nn.Module):
    def __init__(self):
        super().__init__()
        self.ln1  = nn.LayerNorm(D_MODEL)
        self.attn = nn.MultiheadAttention(D_MODEL, HEADS, batch_first=True)
        self.ln2  = nn.LayerNorm(D_MODEL)
        self.ff   = nn.Sequential(
            nn.Linear(D_MODEL, D_FF), nn.GELU(), nn.Linear(D_FF, D_MODEL)
        )
    def forward(self, x):
        a, _ = self.attn(self.ln1(x), self.ln1(x), self.ln1(x), need_weights=False)
        x = x + a
        x = x + self.ff(self.ln2(x))
        return x

class GPT(nn.Module):
    def __init__(self):
        super().__init__()
        self.tok_emb = nn.Embedding(VOCAB, D_MODEL)
        self.pos_emb = nn.Embedding(SEQ_LEN, D_MODEL)
        self.blocks  = nn.Sequential(*[GPTBlock() for _ in range(LAYERS)])
        self.ln_f    = nn.LayerNorm(D_MODEL)
        self.head    = nn.Linear(D_MODEL, VOCAB, bias=False)
    def forward(self, idx):
        pos = torch.arange(idx.size(1), device=idx.device)
        x   = self.tok_emb(idx) + self.pos_emb(pos)
        x   = self.blocks(x)
        x   = self.ln_f(x)
        return self.head(x)

model     = GPT().to(device)
optimizer = torch.optim.AdamW(model.parameters(), lr=LR, fused=True)
scaler    = torch.amp.GradScaler()
n_params  = sum(p.numel() for p in model.parameters())
print(f"Parameters: {n_params/1e6:.1f}M")
print()

print(f"{'Step':>6}  {'Loss':>8}  {'Tokens/s':>12}  {'ms/step':>10}")
print("-" * 46)

total_tokens = 0
train_start  = time.perf_counter()
log_every    = 50
final_loss   = 0.0

for step in range(1, STEPS + 1):
    x   = torch.randint(0, VOCAB, (BATCH, SEQ_LEN), device=device)
    tgt = torch.randint(0, VOCAB, (BATCH, SEQ_LEN), device=device)

    t0 = time.perf_counter()
    with torch.amp.autocast(device_type="cuda"):
        logits = model(x)
        loss   = F.cross_entropy(logits.view(-1, VOCAB), tgt.view(-1))

    scaler.scale(loss).backward()
    scaler.unscale_(optimizer)
    torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
    scaler.step(optimizer)
    scaler.update()
    optimizer.zero_grad(set_to_none=True)
    torch.cuda.synchronize()
    step_time = time.perf_counter() - t0

    final_loss    = loss.item()
    total_tokens += BATCH * SEQ_LEN

    if step % log_every == 0 or step == 1:
        tps = (BATCH * SEQ_LEN) / step_time
        print(f"{step:>6}  {final_loss:>8.4f}  {tps:>12,.0f}  {step_time*1000:>10.1f}")

train_elapsed = time.perf_counter() - train_start
avg_tps       = total_tokens / train_elapsed

print()
print("=" * 64)
print(f"Training complete  ({STEPS} steps)")
print(f"  Total time       : {train_elapsed:.1f} s")
print(f"  Avg throughput   : {avg_tps:,.0f} tokens/s")
print(f"  Final loss       : {final_loss:.4f}")
print("=" * 64)

print()
print("Saving model checkpoint ...")
ckpt_path = "/tmp/gpt_benchmark.pt"
torch.save({
    "model_state": model.state_dict(),
    "config": {
        "vocab": VOCAB, "seq_len": SEQ_LEN, "d_model": D_MODEL,
        "heads": HEADS, "layers": LAYERS, "d_ff": D_FF,
    },
    "training": {
        "steps": STEPS, "batch": BATCH, "lr": LR,
        "final_loss": final_loss, "avg_tokens_per_s": avg_tps,
        "gpu": GPU_NAME, "n_params": n_params,
    },
}, ckpt_path)
ckpt_size_mb = os.path.getsize(ckpt_path) / 1024**2
print(f"  Saved to: {ckpt_path}  ({ckpt_size_mb:.1f} MB)")
with open("/tmp/gpt_benchmark.json", "w") as summary:
    json.dump({"gpu": GPU_NAME, "params": f"{n_params/1e6:.1f}M",
               "tok_s": f"{avg_tps:,.0f}", "loss": f"{final_loss:.4f}"}, summary)
"""


def upload_checkpoint(ssh: list[str], token: str, project_id: str) -> None:
    host = os.environ.get("GITLAB_HOST") or "gitlab.com"
    project = f"https://{host}/api/v4/projects/{project_id}"
    mlflow = f"{project}/ml/mlflow/api/2.0/mlflow"
    name = "gpt-benchmark"
    tags = json.loads(subprocess.check_output(ssh + ["cat /tmp/gpt_benchmark.json"]))
    gpu = re.sub(r"[^A-Za-z0-9_-]", "-", tags["gpu"])
    version = f"{gpu}-{int(time.time())}"
    package = f"{project}/packages/generic/{name}/{version}/model.pt"

    # Transfer opaque bytes; never deserialize a remote PyTorch checkpoint on the client.
    with tempfile.TemporaryFile() as checkpoint, requests.Session() as gitlab:
        print("Fetching checkpoint over SSH …", flush=True)
        subprocess.run(ssh + ["cat /tmp/gpt_benchmark.pt"], stdout=checkpoint, check=True)

        def request(method, url, *, bearer=False, **kwargs):
            def authenticate(prepared):
                if bearer:
                    prepared.headers["Authorization"] = f"Bearer {token}"
                else:
                    prepared.headers["PRIVATE-TOKEN"] = token
                return prepared

            headers = {"Content-Type": "application/octet-stream"} if method == "PUT" else {}
            response = gitlab.request(method, url, auth=authenticate, headers=headers,
                                      allow_redirects=False, timeout=300, **kwargs)
            if 300 <= response.status_code < 400:
                raise RuntimeError(f"Unexpected GitLab redirect from {url}")
            return response

        def upload(url, *, bearer=False):
            checkpoint.seek(0)
            request("PUT", url, data=checkpoint, bearer=bearer).raise_for_status()

        upload(package)
        print(f"Package uploaded: {package}")
        registered = request("POST", f"{mlflow}/registered-models/create", json={"name": name})
        try:
            registered_body = registered.json()
        except ValueError:
            registered_body = None
        if not (
            registered.status_code == 400
            and isinstance(registered_body, dict)
            and registered_body.get("error_code") == "RESOURCE_ALREADY_EXISTS"
        ):
            registered.raise_for_status()
        tags["package"] = package
        created = request("POST", f"{mlflow}/model-versions/create", json={
            "name": name,
            "tags": [{"key": key, "value": tags[key]} for key in ("gpu", "params", "tok_s", "loss", "package")],
        })
        created.raise_for_status()
        model_id = created.json()["model_version"]["version"]
        upload(f"{project}/packages/ml_models/{model_id}/files/model.pt", bearer=True)
        print(f"Uploaded model artifact for {name} version {model_id}.")
        if os.environ.get("GITLAB_NAMESPACE"):
            print(f"Model registry: https://{host}/{os.environ['GITLAB_NAMESPACE']}/-/ml/models")


if __name__ == "__main__":
    token = os.environ.get("GITLAB_TOKEN")
    project_id = os.environ.get("GITLAB_PROJECT_ID", "")
    if token and not project_id.isdecimal():
        raise SystemExit("Set GITLAB_PROJECT_ID to the numeric GitLab project ID.")
    ssh = run_persistent_workload(
        BENCHMARK_CODE_TEMPLATE,
        "workload-4",
        Path(__file__).parent / "job-gpu-workload-4.json",
    )
    if token:
        upload_checkpoint(ssh, token, project_id)
    else:
        print("GITLAB_TOKEN not set; skipping checkpoint upload.")
