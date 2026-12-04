#!/bin/bash
set -eu

source /usr/local/lib/dispersed-http-auth.sh
generate_caddyfile 127.0.0.1:8080 || exit 1

: "${LLAMA_ARG_MODELS_DIR:=/opt/llama-cpp/models}"
if [[ ! -d "${LLAMA_ARG_MODELS_DIR}" ]] ||
    [[ -z "$(find -L "${LLAMA_ARG_MODELS_DIR}" -maxdepth 2 -type f -name '*.gguf' \
        ! -name '*mmproj*' ! -name 'mtp-*' ! -name 'dspark-*' ! -name 'dflash-*' -print -quit)" ]]; then
    echo "Expected a model GGUF (not just companion files) in ${LLAMA_ARG_MODELS_DIR} or an immediate subdirectory." >&2
    exit 1
fi

if [[ -n "${LLAMA_API_KEY:-}" || -n "${LLAMA_ARG_API_KEY_FILE:-}" ]]; then
    echo "LLAMA_API_KEY and LLAMA_ARG_API_KEY_FILE are not supported behind Caddy; use CONTAINER_ACCESS_TOKEN instead." >&2
    exit 1
fi

mapfile -t blocked_vars < <(
    printf '%s\n' LLAMA_ARG_HOST LLAMA_ARG_PORT LLAMA_ARG_REUSE_PORT LLAMA_ARG_API_PREFIX
    compgen -v LLAMA_ARG_CONNECT || true
    compgen -v LLAMA_ARG_SSL_ || true
)
unset "${blocked_vars[@]}"

app_pid=""
caddy_pid=""
shutdown=0
request_shutdown() {
    shutdown=1
    if [[ -n "$caddy_pid" ]]; then kill -TERM "$caddy_pid" 2>/dev/null || true; fi
    if [[ -n "$app_pid" ]]; then kill -TERM "$app_pid" 2>/dev/null || true; fi
}
trap request_shutdown TERM INT

env -u CONTAINER_ACCESS_TOKEN /app/llama-server --host 127.0.0.1 --port 8080 \
    --models-dir "${LLAMA_ARG_MODELS_DIR}" &
app_pid=$!
caddy run --config "${DISPERSED_CADDYFILE}" --adapter caddyfile &
caddy_pid=$!

status=0
if (( shutdown == 0 )); then
    wait -n "${app_pid}" "${caddy_pid}" || status=$?
fi
trap '' TERM INT
if (( shutdown == 1 )); then
    status=0
elif (( status == 0 )); then
    status=1
fi

kill -TERM "${caddy_pid}" "${app_pid}" 2>/dev/null || true
for ((i = 0; i < 50; i++)); do
    if ! kill -0 "${app_pid}" 2>/dev/null && ! kill -0 "${caddy_pid}" 2>/dev/null; then
        break
    fi
    sleep 0.1 || true
done
kill -KILL "${caddy_pid}" "${app_pid}" 2>/dev/null || true
wait "${app_pid}" || true
wait "${caddy_pid}" || true
exit "${status}"
