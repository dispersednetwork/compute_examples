# llama.cpp LLM API

Choose how to supply the GGUF weights:

* **Download on first start:** Run `dispersednetwork/llama-cpp:latest` directly.
  Set `LLAMA_ARG_HF_REPO` to a model and quantization, for example
  `ggml-org/Qwen3-1.7B-GGUF:Q4_K_M`. No custom build is needed.
* **Bundle weights for cold starts:** Place a model `.gguf` in `models/` or one
  immediate subdirectory, alongside any required companion files. Run
  `docker build --platform linux/amd64 -t compute-llama .` from this directory.
  The server reads `/opt/llama-cpp/models` without a startup download or `LLAMA_ARG_HF_REPO`.

Both options serve HTTPS through Caddy on port `8888`. Set `CONTAINER_ACCESS_TOKEN`
at runtime. Send `Authorization: Bearer <token>` or use HTTP Basic authentication
with username `dispersed` and the token as password. For optional SSH on port `22`,
supply your public key in `SSH_PUBKEY` and connect as `dispersed`.
