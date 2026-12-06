#!/usr/bin/env bash
# Run exam_v5 (a Terminal-Bench 4.1 subset from tb4-make-exam5.py) against the
# OpenAI-compatible server on :8090.
#
# TB4 gives every task an 8 h agent budget; AGENT_TIMEOUT_MULTIPLIER caps it
# uniformly (0.125 = 60 min). Record the cap with every result.
# API_BASE overrides the endpoint (default http://127.0.0.1:8090/v1).
#
# Usage: tb4-run.sh <model> [subset]   (subset default: exam5)
set -euo pipefail

MODEL=${1:?usage: tb4-run.sh <model> [subset]}
SUBSET=${2:-exam5}
LAB=$(cd "$(dirname "$0")/.." && pwd)

export GIT_CONFIG_GLOBAL=/dev/null
export OPENAI_API_KEY=${OPENAI_API_KEY:-llama-swap-local}
export PATH="$HOME/.local/bin:$PATH"

exec harbor run \
  -a terminus-2 \
  -m "openai/$MODEL" \
  --ak "api_base=${API_BASE:-http://127.0.0.1:8090/v1}" \
  --agent-timeout-multiplier "${AGENT_TIMEOUT_MULTIPLIER:-0.125}" \
  -n 1 \
  -q \
  -o "$LAB/artifacts/results/exam_v5_tb41/jobs" \
  -p "$LAB/artifacts/tb4-subsets/$SUBSET"
