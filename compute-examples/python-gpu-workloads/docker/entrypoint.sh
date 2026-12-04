#!/bin/bash
set -euo pipefail

if [[ -n "${SSH_PUBKEY:-}" && "${1:-}" != --supervised ]]; then
    exec python3 "$(dirname "$0")/supervise_ssh.py" "$0"
fi
# An init script may handle cancellation and return success. Do not mark ready
# or enter the idle loop after the supervisor has signalled the process group.
trap 'exit 0' TERM INT

if [[ -n "${S3_BUCKET:-}" ]]; then
    S3_MOUNT_PATH="${S3_MOUNT_PATH:-${XDG_DATA_HOME:-${HOME}/.local/share}/s3}"
    mkdir -p "${S3_MOUNT_PATH}"
    echo "Syncing s3://${S3_BUCKET} → ${S3_MOUNT_PATH}"
    s3_opts=()
    read -r -a s3_opts <<< "${S3_SYNC_OPTS:-}"
    AWS_ACCESS_KEY_ID="${AWS_ACCESS_KEY_ID:-}" \
    AWS_SECRET_ACCESS_KEY="${AWS_SECRET_ACCESS_KEY:-}" \
    AWS_DEFAULT_REGION="${AWS_DEFAULT_REGION:-us-east-1}" \
    aws s3 sync "s3://${S3_BUCKET}" "${S3_MOUNT_PATH}" "${s3_opts[@]}"
fi

if [[ -n "${INIT_SCRIPT:-}" ]]; then
    echo "Running INIT_SCRIPT …"
    # Intentional user escape hatch — runs arbitrary shell code supplied by the caller via env var.
    bash -c "${INIT_SCRIPT}"
fi

touch "${XDG_RUNTIME_DIR}/gpu-workload-ready"
echo "Container ready as $(id -un) (uid $(id -u))."
exec sleep infinity
