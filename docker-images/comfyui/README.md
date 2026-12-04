# ComfyUI with bundled assets

`dispersednetwork/comfyui:latest` includes ComfyUI, PyTorch with CUDA,
ComfyUI-Manager, and the Dispersed model downloader custom node.
For CUDA 13.0 drivers, use `dispersednetwork/comfyui-cuda13.0:latest` in the `FROM` line.

Add any of these assets before building:

| Directory | How ComfyUI uses it |
|-----------|---------------------|
| `models/` | Put weights in category folders such as `models/checkpoints/`. The inherited `extra_model_paths.yaml` discovers `/opt/comfyui/models/` in place; startup never copies the weights. |
| `custom_nodes/` | On first start, the image seeds `/opt/comfyui/custom_nodes/` into `$XDG_DATA_HOME/comfyui/custom_nodes/`. For nodes with Python dependencies, enable the optional install in the Dockerfile. |
| `workflows/` | On first start, the image seeds `/opt/comfyui/user/default/workflows/` into `$XDG_DATA_HOME/comfyui/user/default/workflows/`. |

Seeding skips custom nodes and workflows already present in `$XDG_DATA_HOME/comfyui/`.
To pick up updated baked files on persistent storage, back up and remove only the
entries you want to refresh, then restart with the updated image.

Run `docker build --platform linux/amd64 -t compute-comfyui .` from this directory.
Caddy serves HTTPS on port `8888`; pass `CONTAINER_ACCESS_TOKEN` at startup.
Use it as a Bearer token or as the Basic password for `dispersed`.
For key-only SSH on port `22`, supply your public key in `SSH_PUBKEY`.
