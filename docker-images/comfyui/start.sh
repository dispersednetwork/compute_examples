#!/bin/bash
set -eu

source /usr/local/lib/dispersed-http-auth.sh
generate_caddyfile 127.0.0.1:8188 || exit 1

data_dir="${XDG_DATA_HOME}/comfyui"
workflows="${data_dir}/user/default/workflows"
mkdir -p "${workflows}" "${XDG_CACHE_HOME}/comfyui"
# Link bundled files into the writable base directory without duplicating weights.
cp -rs --update=none /opt/comfyui/models /opt/comfyui/custom_nodes "${data_dir}/"
if [[ -d /opt/comfyui/starter_workflows ]]; then
    cp -r --update=none /opt/comfyui/starter_workflows/. "${workflows}/"
fi

env -u CONTAINER_ACCESS_TOKEN /opt/comfyui/venv/bin/python /opt/comfyui/main.py \
    --listen 127.0.0.1 --port 8188 \
    --base-directory "${data_dir}" --temp-directory "${XDG_CACHE_HOME}/comfyui" &
app_pid=$!
caddy run --config "${DISPERSED_CADDYFILE}" --adapter caddyfile &
caddy_pid=$!

stop_services() {
    kill "${app_pid}" "${caddy_pid}" 2>/dev/null || true
    wait
}
trap stop_services EXIT
trap 'exit 143' TERM
trap 'exit 130' INT
wait -n
