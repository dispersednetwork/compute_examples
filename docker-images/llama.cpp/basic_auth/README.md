# llama.cpp with Basic authentication

`dispersednetwork/llama-cpp:latest` includes Caddy on HTTPS port 8888.
It replaces the legacy nginx proxy and `BASIC_AUTH` setting. Pass
`CONTAINER_ACCESS_TOKEN` at runtime. For a browser login, use `dispersed` as
the Basic username and the token as the password. API clients can also send
`Authorization: Bearer <token>`.

SSH uses the `dispersed` account on port 22 with `SSH_PUBKEY`.
