#!/usr/bin/env bash
# domain30 for the 2026-08-19 Unsloth requant of Qwen3.8-27B, both arms
# back-to-back: Q4_K_XL first, then Q6_K_XL. ~6.5 h each.
#
# Why: Unsloth rebuilt the whole GGUF repo on 2026-08-19 12:42-13:43 UTC. Their
# docs page (unsloth.ai/docs/basics/dynamic-3.0-ggufs) went up after the upload
# and calls it "an update of our first shared early preview version of Dynamic
# v3.0", with no dates and no statement of which build was the preview. The HF
# README's "(preview)" label sits on the old and new files alike. Treat
# "we benchmarked the preview" as inference, not fact. What IS measured is the
# recalibration:
# quantize.imatrix.chunks_count 45 -> 1251, a 28x larger corpus that Unsloth
# describe as refined for agentic coding — which is what this suite measures. Measured against the files that produced our 36/64 (Q4) and
# 37/64 (Q6) rows: 306/866 and 277/866 tensors changed type respectively, and
# ssm_alpha/ssm_beta went Q4_K -> Q8_0 and Q5_K -> Q8_0. Qwen3.6 keeps those
# same tensors at F32 in every quant, so all our 3.8 rows carried a handicap no
# 3.6 row did. These runs re-measure that. See the llama-swap.yaml comment on
# `qwen38-27b-20260819` for the full provenance.
#
# CONFOUND, accepted deliberately: this runs on llama.cpp b10502 while all nine
# existing scoreboard rows were measured on b10362. A delta here is
# "new quant + new binary". The control that would separate them (qwen36-27b
# re-run on b10502) was not run. Do not quote these as a pure quant effect.
#
# Score with:
#   tb21-scoreboard.py --suite domain20,domain30-delta,domain30 --suite-label domain30
#
# No `set -e`: arm 1 failing must not stop arm 2 from running overnight.
set -uo pipefail

LAB=$(cd "$(dirname "$0")/.." && pwd)
cd "$LAB"

# Self-contained: this runs from a systemd --user timer with a minimal PATH.
export PATH="$HOME/.local/bin:$PATH"

SUBSET=domain30
MODELS_DIR=/media/simple/llm/models/Qwen3.8-27B
LOGDIR="$LAB/artifacts/logs/requant-20260819"
mkdir -p "$LOGDIR"

# model-name : gguf : exact byte size of the 2026-08-19 rebuild
ARMS=(
  "qwen38-27b-20260819:$MODELS_DIR/Qwen3.8-27B-UD-Q4_K_XL.gguf:17559178144"
  "qwen38-27b-q6-20260819:$MODELS_DIR/Qwen3.8-27B-UD-Q6_K_XL.gguf:25299061664"
)

# Preflight everything before burning 13 h: a truncated GGUF still loads and
# scores badly, and an unknown model name only fails once harbor is 30 min in.
known=$(curl -fsS -m 10 http://127.0.0.1:8090/v1/models \
  | python3 -c 'import json,sys; print(" ".join(m["id"] for m in json.load(sys.stdin)["data"]))') \
  || { echo "FATAL: llama-swap not responding on :8090"; exit 1; }

fail=0
for arm in "${ARMS[@]}"; do
  IFS=: read -r model gguf want <<<"$arm"
  have=$(stat -c %s "$gguf" 2>/dev/null || echo 0)
  [ "$have" = "$want" ] || { echo "FATAL: $gguf size $have != $want"; fail=1; }
  case " $known " in *" $model "*) ;; *) echo "FATAL: unknown model '$model'"; fail=1;; esac
done
[ "$fail" = 0 ] || { echo "preflight failed — nothing run"; exit 1; }

command -v harbor >/dev/null || { echo "FATAL: harbor not on PATH"; exit 1; }

echo "==> requant sweep start $(date -Is)  llama.cpp=$(readlink -f /srv/selfhost/llm/llama.cpp/current | xargs basename)"
for arm in "${ARMS[@]}"; do
  IFS=: read -r model gguf want <<<"$arm"
  echo "==> $model on $SUBSET start $(date -Is)"
  TERM=dumb NO_COLOR=1 ./scripts/tb21-run.sh "$model" "$SUBSET" \
    > "$LOGDIR/$model-$(date +%Y%m%d-%H%M%S).log" 2>&1 \
    || echo "!! $model exited $?"
  echo "==> $model done $(date -Is)"
done
echo "==> requant sweep done $(date -Is)"
