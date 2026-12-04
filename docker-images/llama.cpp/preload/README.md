# llama.cpp with bundled models

Place a model `.gguf` in `models/` or one immediate subdirectory before building. Projection and draft-model companions do not count on their own. The Dockerfile copies the files into
`/opt/llama-cpp/models` as `root:root` and sets `LLAMA_ARG_MODELS_DIR` to that path.
The server runs as `dispersed` and serves the bundled models without `LLAMA_ARG_HF_REPO`.

Caddy serves HTTPS on port 8888. Supply `CONTAINER_ACCESS_TOKEN` at runtime;
send it as a Bearer token or as the Basic password for `dispersed`.
