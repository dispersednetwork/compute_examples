FROM dispersednetwork/llama-cpp:latest
COPY --chown=root:root models/ /opt/llama-cpp/models/
ENV LLAMA_ARG_MODELS_DIR=/opt/llama-cpp/models
LABEL com.dispersed.recipe-standard="1.0"
