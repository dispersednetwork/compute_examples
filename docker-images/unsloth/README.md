# Compute Unsloth Example

A minimal Dockerfile and entrypoint wrapper for the official Unsloth image, adapted for use on the Dispersed network.

This wrapper allows the SSH key to be passed in as `SSH_PUBKEY` (used by Dispersed) instead of `SSH_KEY` (expected by Unsloth).

This wrapper uses the third-party Unsloth image directly rather than the Dispersed Recipe Standard, so the SSH user remains `unsloth`.

Unsloth Docker image:  
https://hub.docker.com/r/unsloth/unsloth

Unsloth GitHub:  
https://github.com/unslothai/unsloth
