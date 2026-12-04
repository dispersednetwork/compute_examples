# Compute Examples

Examples and Docker images for running workloads on [Dispersed Compute](https://dispersed.com/).

## Docker images

| Image | Description | README |
|-------|-------------|--------|
| `docker-images/base/` | Recipe Standard 1.0 base with rootless SSH as `dispersed` (UID/GID `10000:10000`) | [README](docker-images/base/README.md) |
| `docker-images/comfyui/` | Standard 1.0 ComfyUI with optional bundled assets and token-authenticated HTTPS on port 8888 | [README](docker-images/comfyui/README.md) |
| `docker-images/unsloth/` | Third-party Unsloth wrapper outside Standard 1.0; accepts `SSH_PUBKEY` for user `unsloth` | [README](docker-images/unsloth/README.md) |
| `docker-images/llama.cpp/` | Standard 1.0 llama.cpp server with SSH as `dispersed`, token-authenticated HTTPS, and optional bundled models | [README](docker-images/llama.cpp/README.md) |

## Compute examples

| Example | Description | README |
|---------|-------------|--------|
| `compute-examples/python-gpu-workloads/` | GPU benchmark scripts and batch job runners — persistent SSH, baked-in batch, and S3 script runner modes | [README](compute-examples/python-gpu-workloads/README.md) |
