#!/bin/bash
# serve.sh MODEL [slots] [ctx]  - one local model at a time, reachable only from this machine and the lab container
docker rm -f aie-llm >/dev/null 2>&1
MSYS_NO_PATHCONV=1 docker run -d --name aie-llm --gpus all --network aie-net -p 127.0.0.1:8099:8080 -v "${MODELS:?folder with the .gguf files}:/m:ro" ghcr.io/ggml-org/llama.cpp:server-cuda -m /m/$1.gguf -np ${2:-2} -c ${3:-49152} --jinja --host 0.0.0.0 "${@:4}" >/dev/null
for i in $(seq 110); do curl -s -m 3 http://127.0.0.1:8099/health | grep -q ok && echo "$1 ready after ${SECONDS}s" && exit 0; docker ps -q -f name=aie-llm | grep -q . || { docker logs aie-llm 2>&1 | tail -15; exit 1; }; sleep 4; done; echo "not ready"; docker logs aie-llm 2>&1 | tail -5
