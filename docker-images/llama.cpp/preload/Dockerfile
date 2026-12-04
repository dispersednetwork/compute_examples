# syntax=docker/dockerfile:1.19
FROM dispersednetwork/llama-cpp:latest
USER root
COPY --chown=root:root --chmod=a+rX,go-w --exclude=put_models_here.txt models/ /opt/llama-cpp/models/
COPY --chown=root:root --chmod=0755 start.sh /opt/llama-cpp/start-preloaded.sh
USER dispersed
ENV LLAMA_ARG_MODELS_DIR=/opt/llama-cpp/models
CMD ["/opt/llama-cpp/start-preloaded.sh"]
LABEL com.dispersed.recipe-standard="1.0"
