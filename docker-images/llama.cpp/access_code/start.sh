#!/bin/bash
set -eu

source /usr/local/lib/dispersed-http-auth.sh
generate_caddyfile 127.0.0.1:8080 || exit 1

: "${LLAMA_ARG_MODELS_DIR:=/opt/llama-cpp/models}"
if [[ ! -d "${LLAMA_ARG_MODELS_DIR}" ]] ||
    [[ -z "$(find "${LLAMA_ARG_MODELS_DIR}" -type f -name '*.gguf' -print -quit)" ]]; then
    echo "Expected at least one .gguf file in ${LLAMA_ARG_MODELS_DIR}. Add models before building." >&2
    exit 1
fi

env -u CONTAINER_ACCESS_TOKEN /app/llama-server --host 127.0.0.1 --port 8080 \
    --models-dir "${LLAMA_ARG_MODELS_DIR}" &
app_pid=$!
caddy run --config "${DISPERSED_CADDYFILE}" --adapter caddyfile &
caddy_pid=$!

shutdown=0
trap 'shutdown=1; kill -TERM "${caddy_pid}" "${app_pid}" 2>/dev/null || true' TERM INT
status=0
wait -n "${app_pid}" "${caddy_pid}" || status=$?
if (( shutdown == 0 && status == 0 )); then
    status=1
fi

kill -TERM "${caddy_pid}" "${app_pid}" 2>/dev/null || true
for ((i = 0; i < 50; i++)); do
    if ! kill -0 "${app_pid}" 2>/dev/null && ! kill -0 "${caddy_pid}" 2>/dev/null; then
        break
    fi
    sleep 0.1
done
kill -KILL "${caddy_pid}" "${app_pid}" 2>/dev/null || true
wait "${app_pid}" || true
wait "${caddy_pid}" || true
exit "${status}"
