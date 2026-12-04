# llama.cpp with bundled models

Place GGUF models in `models/` before building. The Dockerfile copies them into
`/opt/llama-cpp/models` as `root:root` and sets `LLAMA_ARG_MODELS_DIR` to that path.
The server runs as `dispersed` and reads the bundled models at startup.

Caddy serves HTTPS on port 8888. Supply `CONTAINER_ACCESS_TOKEN` at runtime;
send it as a Bearer token or as the Basic password for `dispersed`.
