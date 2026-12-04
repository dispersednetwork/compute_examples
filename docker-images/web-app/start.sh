#!/bin/bash
set -eu

source /usr/local/lib/dispersed-http-auth.sh
generate_caddyfile 127.0.0.1:8000 || exit 1

app_pid=""
caddy_pid=""
shutdown=0
request_shutdown() {
    shutdown=1
    if [[ -n "$caddy_pid" ]]; then kill -TERM "$caddy_pid" 2>/dev/null || true; fi
    if [[ -n "$app_pid" ]]; then kill -TERM "$app_pid" 2>/dev/null || true; fi
}
trap request_shutdown TERM INT

env -u CONTAINER_ACCESS_TOKEN python3 /opt/web-app/server.py &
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
