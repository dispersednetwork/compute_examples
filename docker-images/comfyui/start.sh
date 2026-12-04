#!/bin/bash
set -eu

source /usr/local/lib/dispersed-http-auth.sh
generate_caddyfile 127.0.0.1:8188 || exit 1

data_dir="${XDG_DATA_HOME}/comfyui"
workflows="${data_dir}/user/default/workflows"
COMFY_STATE="${XDG_STATE_HOME}/comfyui"
mkdir -p "${workflows}" "${XDG_CACHE_HOME}/comfyui" "${COMFY_STATE}"
# Link bundled weights into the writable base directory without duplicating them;
# activate the bundled nodes and copy starter workflows so they remain writable.
models="${data_dir}/models"
mkdir -p "${models}"
while IFS= read -r -d '' link; do
    # cp -rs makes an absolute link to the same relative path in the image.
    if [[ "$(readlink "${link}")" == "/opt/comfyui/models/${link#"${models}"/}" ]]; then
        rm -f -- "${link}"
    fi
done < <(find -H "${models}" -type l -xtype l -lname '/opt/comfyui/models/*' -print0)
cp -rs --update=none /opt/comfyui/models "${data_dir}/"
python3 /opt/comfyui/sync_nodes.py "${data_dir}"
if [[ -d /opt/comfyui/starter_workflows ]]; then
    cp -r --update=none /opt/comfyui/starter_workflows/. "${workflows}/"
fi

env -u CONTAINER_ACCESS_TOKEN /opt/comfyui/venv/bin/python /opt/comfyui/main.py \
    --listen 127.0.0.1 --port 8188 \
    --base-directory "${data_dir}" --temp-directory "${XDG_CACHE_HOME}/comfyui" \
    --database-url "sqlite:///${COMFY_STATE}/comfyui.db" &
app_pid=$!
caddy run --config "${DISPERSED_CADDYFILE}" --adapter caddyfile &
caddy_pid=$!

shutdown=0
trap 'shutdown=1; kill -TERM "${caddy_pid}" "${app_pid}" 2>/dev/null || true' TERM INT
status=0
wait -n "${app_pid}" "${caddy_pid}" || status=$?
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
