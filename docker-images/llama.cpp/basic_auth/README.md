# llama.cpp with Basic authentication

`dispersednetwork/llama-cpp:latest` includes Caddy on HTTPS port 8888.
Its inherited launcher requires `LLAMA_ARG_HF_REPO` (for example, `ggml-org/Qwen3-1.7B-GGUF:Q4_K_M`)
alongside `CONTAINER_ACCESS_TOKEN` at runtime. For a browser login, use `dispersed` as
the Basic username and the token as the password. API clients can also send
`Authorization: Bearer <token>`.

SSH uses the `dispersed` account on port 22 with `SSH_PUBKEY`.
