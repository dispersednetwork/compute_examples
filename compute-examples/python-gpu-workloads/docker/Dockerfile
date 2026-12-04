FROM dispersednetwork/pytorch-pytorch:2.7.1-cuda12.8-cudnn9-runtime

USER root

COPY --chown=root:root --chmod=0644 requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt \
    && rm -f /tmp/requirements.txt

COPY --chown=root:root --chmod=0755 entrypoint.sh /opt/gpu-workloads/entrypoint.sh
COPY --chown=root:root --chmod=0644 supervise_ssh.py /opt/gpu-workloads/supervise_ssh.py

USER dispersed
WORKDIR /home/dispersed

CMD ["/opt/gpu-workloads/entrypoint.sh"]
LABEL com.dispersed.recipe-standard="1.0"
