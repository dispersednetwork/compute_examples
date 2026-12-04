# llama.cpp base

This minimal example inherits the server and startup settings from
`dispersednetwork/llama-cpp:latest` (Dispersed Recipe Standard 1.0).
Pass `SSH_PUBKEY` to connect as `dispersed` on SSH port 22.
For the API, connect to Caddy on HTTPS port 8888 with `CONTAINER_ACCESS_TOKEN`
as a Bearer token or as the Basic password for `dispersed`.
