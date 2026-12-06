#!/usr/bin/env bash
# domain30 for `qwen38-27b-q6`: Qwen3.8-27B at UD-Q6_K_XL instead of the
# UD-Q4_K_XL every other 3.8 arm uses. Everything else — MTP head, samplers,
# --reasoning-budget 8192, -c 131072 — is identical to `qwen38-27b`, so the
# delta is the quant alone.
#
# Question: does the quant matter on 3.8? The Qwen3.6 pair says one task
# (41/64 Q6 vs 40/64 Q4 on domain30), which is inside noise. A second pair
# pointing the same way is worth more than either on its own.
#
# Records under its own model name: tb21-scoreboard.py merges by served name
# and takes the newest job per task, so a shared name would overwrite a row.
#
# Score with:
#   tb21-scoreboard.py --suite domain20,domain30-delta,domain30 --suite-label domain30
set -uo pipefail

LAB=$(cd "$(dirname "$0")/.." && pwd)
cd "$LAB"

MODEL=qwen38-27b-q6
SUBSET=domain30
GGUF=/media/simple/llm/models/Qwen3.8-27B/Qwen3.8-27B-UD-Q6_K_XL.gguf
GGUF_BYTES=25924152384
LOGDIR="$LAB/artifacts/logs/domain20-sweep"
mkdir -p "$LOGDIR"

# A truncated download would still load and score badly. Check before burning 6 h.
have=$(stat -c %s "$GGUF" 2>/dev/null || echo 0)
[ "$have" = "$GGUF_BYTES" ] || { echo "gguf size $have != $GGUF_BYTES — aborting"; exit 1; }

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
