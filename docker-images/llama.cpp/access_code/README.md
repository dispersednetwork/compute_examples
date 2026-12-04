# llama.cpp with a container access token

Dispersed supplies `CONTAINER_ACCESS_TOKEN` for the run. Connect to Caddy on
HTTPS port 8888 with `Authorization: Bearer <token>`, or use HTTP Basic
authentication with username `dispersed` and the token as the password.

As in [`preload`](../preload/README.md), place a model `.gguf` in `models/` or one immediate subdirectory before
building. The Dockerfile sets `LLAMA_ARG_MODELS_DIR` to `/opt/llama-cpp/models`,
where the `dispersed` user can read the root-owned model files. No `LLAMA_ARG_HF_REPO` is required.
