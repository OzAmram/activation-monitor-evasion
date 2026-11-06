#!/bin/bash
# 2026-11-06 (user: run Llama too, big1 budget reset): rent two big1 pods with the shared /workspace volume and a GPU
# that holds Llama 3.3 70B in bf16 (B300 288 GB or B200 180 GB; anything else, or no volume, is stopped and retried),
# run MODEL=llama33 scripts/run_b21_split.sh a / b on them, and stop each pod when its job ends.
# Log: logs/llama33_pods.log; job logs logs/pod_llama33_{a,b}.log.
cd /workspace/activation_monitors
start_one() {  # prints the pod id
  for i in $(seq 1 30); do
    out=$(sudo -n gpu-launch start big1 2>&1 | grep -v -i "token\|key")
    id=$(echo "$out" | grep -oE "^started [a-z0-9]+" | cut -d' ' -f2)
    if [ -n "$id" ]; then
      if echo "$out" | grep -q "Volume at /workspace: yes" && echo "$out" | grep -qE "B300|B200"; then
        echo "$(date -u) $out" >> logs/llama33_pods.log; echo $id; return 0
      fi
      echo "$(date -u) unsuitable, stopping: $out" >> logs/llama33_pods.log; sudo -n gpu-launch stop $id > /dev/null 2>&1
    else
      echo "$(date -u) attempt $i: none" >> logs/llama33_pods.log
    fi
    sleep 300
  done
  return 1
}
for part in a b; do
  id=$(start_one) || { echo "$(date -u) no pod for part $part" >> logs/llama33_pods.log; exit 1; }
  (bash /workspace/scratch_main/pod_start.sh $id llama33_$part env MODEL=llama33 bash scripts/run_b21_split.sh $part \
     >> logs/llama33_pods.log 2>&1
   bash /workspace/scratch_main/pod_stop_when_done.sh $id llama33_$part >> logs/llama33_pods.log 2>&1) &
  sleep 5
done
wait
echo "$(date -u) both Llama pods done" >> logs/llama33_pods.log
