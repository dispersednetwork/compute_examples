# Compute ComfyUI

This recipe extends `dispersednetwork/basic-auth:v1` with ComfyUI and PyTorch
for CUDA 12.8. Caddy serves HTTPS on port **8888**. Pass `CONTAINER_ACCESS_TOKEN`
at runtime. Use `Authorization: Bearer <token>` for API calls, or sign in with
HTTP Basic authentication (username `dispersed`, password = token).
ComfyUI listens on `127.0.0.1:8188` inside the container. SSH uses port 22 and `SSH_PUBKEY`.

To bundle assets, add them to these optional build-context directories before building:

| Directory | Use |
|-----------|-----|
| `models/` | Store weights in ComfyUI category folders, such as `models/checkpoints/`. |
| `extensions/` | Add custom nodes. Install any node-specific Python dependencies into `/opt/comfyui/venv` at build time. |
| `workflows/` | Seed `user/default/workflows/` on startup. Existing workflows are preserved. |

The app runs as `dispersed` (UID/GID `10000:10000`). `/opt/comfyui` is read-only
to that user. Inputs, outputs, and user workflows live in `${XDG_DATA_HOME}/comfyui`
(default `/home/dispersed/.local/share/comfyui`); temporary files use `${XDG_CACHE_HOME}/comfyui`.
The SQLite database lives in `${XDG_STATE_HOME}/comfyui/comfyui.db` (default directory `/home/dispersed/.local/state/comfyui/`).
Bundled models appear as links under the writable data directory. Bundled custom nodes run from a writable copy. On an image upgrade, ComfyUI activates the new bundle as a unit. User-installed nodes and runtime-created files in retained nodes carry forward; the image wins filename conflicts. Workflows stay in their own directory.

You can mount `custom_nodes/` directly. User-installed nodes and their links stay in place. Previous bundles remain under `custom_nodes/.node-bundles.disabled/release-*/` for recovery. When an image first claims an existing node name, its original entry moves to that release's `replaced/` directory. Backups from older images remain under `${XDG_DATA_HOME}/comfyui/.node-bundles/`.

For prebuilt recipes, see [`dispersednetwork/comfyui`](https://hub.docker.com/r/dispersednetwork/comfyui)
and [`dispersednetwork/comfyui-cuda13.0`](https://hub.docker.com/r/dispersednetwork/comfyui-cuda13.0).
