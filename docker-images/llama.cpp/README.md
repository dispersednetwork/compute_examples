# llama.cpp examples

All four variants inherit Dispersed Recipe Standard 1.0 from `dispersednetwork/llama-cpp:latest`.
SSH listens on port 22 for user `dispersed` (UID/GID `10000:10000`) when you pass `SSH_PUBKEY`.
Caddy serves the llama.cpp API over HTTPS on port 8888. Pass `CONTAINER_ACCESS_TOKEN`
at runtime and use it as a Bearer token or as the Basic password for `dispersed`.

| Variant | Use |
|---------|-----|
| [`base`](base/README.md) | Start from the official server with built-in SSH and token authentication. |
| [`basic_auth`](basic_auth/README.md) | Use the base server's built-in Basic authentication; no separate proxy configuration. |
| [`preload`](preload/README.md) | Bake GGUF models into the image under `/opt/llama-cpp/models`. |
| [`access_code`](access_code/README.md) | Same bundled-model image as `preload`; authenticate with the token Dispersed supplies for the run. |
