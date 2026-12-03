#!/bin/sh
set -eu
if [ "${AI_MODE:-auto}" = auto ]; then
  v=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits 2>/dev/null | head -1 || true)
  r=$(awk '/MemTotal/ {print int($2/1024)}' /proc/meminfo)
  if [ -r /sys/fs/cgroup/memory.max ]; then
    lim=$(cat /sys/fs/cgroup/memory.max); if [ "$lim" != max ] && [ "$((lim/1048576))" -lt "$r" ]; then r=$((lim/1048576)); fi
  fi
  if [ "${v:-0}" -ge 12288 ]; then AI_MODE=full
  elif [ "${v:-0}" -ge 4096 ] || [ "$r" -ge 16384 ]; then AI_MODE=lite
  else AI_MODE=off; fi
fi
case "$AI_MODE" in full|lite|off) ;; *) echo 'Invalid AI_MODE'; exit 1;; esac
export AI_MODE
mkdir -p "$APP_DATA_DIR/backup"
echo "AI_MODE=$AI_MODE"
exec python -m uvicorn server:app --host 0.0.0.0 --port 8000
