#!/bin/bash
# all reviewers one after the other. usage: chain.sh "model:slots" ...
cd "$(dirname "$0")/.."
for m in "$@"; do n=${m%%:*}; s=${m##*:}; SECONDS=0
  bash study_2_checks/serve.sh $n $s $((17408*s)) --reasoning-budget 4000 --reasoning-budget-message " I have thought enough and will now give the final JSON answer." || { echo "SERVE FAILED $n"; continue; }
  docker logs aie-llm 2>&1 | grep -iE "offloaded|CPU.* model buffer|CUDA.* model buffer" | tail -3 | cut -c1-140
  MSYS_NO_PATHCONV=1 docker exec aie-lab bash /code/pipeline.sh $n $s; date +%T
done; echo CHAIN DONE
