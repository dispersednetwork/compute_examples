# syntax=docker/dockerfile:1.19
FROM dispersednetwork/comfyui:latest

USER root
COPY --chown=root:root --chmod=a+rX,go-w --exclude=.gitkeep models/ /opt/comfyui/models/
COPY --chown=root:root --chmod=a+rX,go-w --exclude=.gitkeep custom_nodes/ /opt/comfyui/custom_nodes/
COPY --chown=root:root --chmod=a+rX,go-w --exclude=.gitkeep workflows/ /opt/comfyui/user/default/workflows/
# Optional: install dependencies for bundled custom nodes.
# RUN set -e; for req in /opt/comfyui/custom_nodes/*/requirements.txt; do \
#         if [ -f "$req" ]; then pip install --no-cache-dir -r "$req"; fi; done

USER dispersed
LABEL com.dispersed.recipe-standard="1.0"
