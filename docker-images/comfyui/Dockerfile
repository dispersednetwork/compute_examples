# syntax=docker/dockerfile:1.19
FROM dispersednetwork/basic-auth:v1

USER root
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        git python3 python3-pip python3-venv ffmpeg libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/* \
    && find / -xdev -type f -perm /6000 -exec chmod u-s,g-s {} +

RUN git clone --depth 1 https://github.com/Comfy-Org/ComfyUI.git /opt/comfyui
WORKDIR /opt/comfyui
RUN python3 -m venv venv \
    && venv/bin/pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cu128 torch torchvision torchaudio \
    && venv/bin/pip install --no-cache-dir -r requirements.txt

COPY --chown=root:root --chmod=a+rX,go-w --exclude=.gitkeep models/ /opt/comfyui/models/
COPY --chown=root:root --chmod=a+rX,go-w --exclude=.gitkeep extensions/ /opt/comfyui/custom_nodes/
RUN bash -o pipefail -c 'tar --sort=name --mtime=@0 --owner=0 --group=0 -cf - -C custom_nodes . \
    | sha256sum | cut -d" " -f1 > node-bundle.version'
COPY --chown=root:root --chmod=0644 sync_nodes.py /opt/comfyui/sync_nodes.py
COPY --chown=root:root --chmod=a+rX,go-w --exclude=.gitkeep workflows/ /opt/comfyui/starter_workflows/
COPY --chown=root:root --chmod=0755 start.sh /opt/comfyui/start.sh

USER dispersed
WORKDIR /home/dispersed
EXPOSE 8888 22
HEALTHCHECK --interval=10s --timeout=6s --start-period=60s CMD ["bash", "-c", ". /usr/local/lib/dispersed-http-auth.sh && http_auth_healthcheck"]
CMD ["/opt/comfyui/start.sh"]
LABEL com.dispersed.recipe-standard="1.0"
