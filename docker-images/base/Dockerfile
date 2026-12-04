# syntax=docker/dockerfile:1
FROM dispersednetwork/base:v1

# To install a CLI from the same snapshot as the base image, uncomment:
# USER root
# RUN snapshot="$(cat /usr/local/share/dispersed/apt-snapshot)" \
#     && printf '%s\n' 'Types: deb' "URIs: https://snapshot.ubuntu.com/ubuntu/${snapshot}/" \
#         'Suites: noble noble-updates noble-security' 'Components: main universe' \
#         'Signed-By: /usr/share/keyrings/ubuntu-archive-keyring.gpg' 'Check-Valid-Until: no' \
#         > /etc/apt/sources.list.d/ubuntu.sources \
#     && apt-get update --error-on=any \
#     && apt-get install -y --no-install-recommends jq \
#     && rm -rf /var/lib/apt/lists/* \
#     && find / -xdev -type f -perm /6000 -exec chmod u-s,g-s {} +
# USER dispersed

LABEL com.dispersed.recipe-standard="1.0"
