# Compute Base

`dispersednetwork/base:v1` provides rootless SSH on port 22. The `dispersed`
user (UID/GID `10000:10000`) has home directory `/home/dispersed` and no `sudo`.
Pass your SSH **public** key in `SSH_PUBKEY` at container startup.
The Dockerfile shows how to install `jq` from the base image's recorded Ubuntu snapshot.

To test locally, run these commands from this directory:

```sh
docker build --platform linux/amd64 -t compute-base .
docker run --rm --platform linux/amd64 -p 127.0.0.1:2222:22 \
  -e SSH_PUBKEY="$(cat ~/.ssh/id_ed25519.pub)" compute-base
```

In another terminal:

```sh
ssh -p 2222 dispersed@localhost
```

See the [Dispersed Recipe Standard](https://docs.dispersed.com/service-consumers/recipe-standard) for the runtime contract.
