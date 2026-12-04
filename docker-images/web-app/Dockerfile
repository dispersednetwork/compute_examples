# syntax=docker/dockerfile:1
FROM dispersednetwork/basic-auth:v1

USER root
RUN snapshot="$(cat /usr/local/share/dispersed/apt-snapshot)" \
    && printf '%s\n' 'Types: deb' "URIs: https://snapshot.ubuntu.com/ubuntu/${snapshot}/" \
        'Suites: noble noble-updates noble-security' 'Components: main universe' \
        'Signed-By: /usr/share/keyrings/ubuntu-archive-keyring.gpg' 'Check-Valid-Until: no' \
        > /etc/apt/sources.list.d/ubuntu.sources \
    && apt-get update --error-on=any \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends python3 \
    && rm -rf /var/lib/apt/lists/* \
    && find / -xdev -type f -perm /6000 -exec chmod u-s,g-s {} + \
    && mkdir -p /opt/web-app
COPY --chown=root:root --chmod=0644 server.py /opt/web-app/
COPY --chown=root:root --chmod=0755 start.sh /opt/web-app/

USER dispersed
WORKDIR /home/dispersed
EXPOSE 8888 22
HEALTHCHECK --interval=10s --timeout=6s --start-period=15s CMD ["bash", "-c", ". /usr/local/lib/dispersed-http-auth.sh && http_auth_healthcheck /health"]
CMD ["/opt/web-app/start.sh"]
LABEL com.dispersed.recipe-standard="1.0"
