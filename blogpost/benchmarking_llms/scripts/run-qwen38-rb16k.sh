#!/usr/bin/env bash
# domain30 for `qwen38-27b-rb16k`: Qwen3.8 with --reasoning-budget 16384
# instead of the 8192 every other arm shares.
#
# Question: how much of Qwen3.8's domain30 result is the shared configuration
# rather than the model? It failed 10 of 30 tasks by timeout against 2 wrong
# answers, and emits a median 15,366 completion tokens per task against
# Qwen3.6-27B's 6,326 at the same step count.
#
# Records under a DIFFERENT model name on purpose — tb21-scoreboard.py merges by
# served name and takes the newest job per task, so reusing `qwen38-27b` would
# overwrite its published 36/64 row.
#
# Score both together with:
#   tb21-scoreboard.py --suite domain20,domain30-delta --suite-label domain30
set -uo pipefail

LAB=$(cd "$(dirname "$0")/.." && pwd)
cd "$LAB"

MODEL=qwen38-27b-rb16k
SUBSET=domain30
LOGDIR="$LAB/artifacts/logs/domain20-sweep"
mkdir -p "$LOGDIR"

known=$(curl -fsS -m 10 http://127.0.0.1:8090/v1/models \
  | python3 -c 'import json,sys; print(" ".join(m["id"] for m in json.load(sys.stdin)["data"]))') \
  || { echo "llama-swap not responding on :8090"; exit 1; }
case " $known " in
  *" $MODEL "*) ;;
  *) echo "unknown model '$MODEL' — known: $known"; exit 1;;
esac

echo "==> $MODEL on $SUBSET start $(date -Is)"
TERM=dumb NO_COLOR=1 ./scripts/tb21-run.sh "$MODEL" "$SUBSET" \
  > "$LOGDIR/$MODEL-$(date +%Y%m%d-%H%M%S).log" 2>&1 \
  || echo "!! exited $?"
echo "==> $MODEL done $(date -Is)"
