# Compute Examples

Examples and Docker images for running workloads on [Dispersed Compute](https://dispersed.com/).

## Docker images

These examples extend official [Dispersed Recipe Standard 1.0](https://docs.dispersed.com/service-consumers/recipe-standard) images.

| Image | Description | README |
|-------|-------------|--------|
| `docker-images/base/` | Basic OS and CLI tools with key-only SSH | [README](docker-images/base/README.md) |
| `docker-images/web-app/` | Python HTTP server behind Caddy with authenticated HTTPS | [README](docker-images/web-app/README.md) |
| `docker-images/comfyui/` | ComfyUI with bundled models, custom nodes, and workflows | [README](docker-images/comfyui/README.md) |
| `docker-images/llama.cpp/` | llama.cpp LLM API with bundled GGUF weights | [README](docker-images/llama.cpp/README.md) |

## Compute examples

| Example | Description | README |
|---------|-------------|--------|
| `compute-examples/python-gpu-workloads/` | GPU benchmark scripts and batch job runners — persistent SSH, baked-in batch, and S3 script runner modes | [README](compute-examples/python-gpu-workloads/README.md) |
