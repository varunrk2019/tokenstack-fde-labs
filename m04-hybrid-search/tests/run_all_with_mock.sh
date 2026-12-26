#!/usr/bin/env bash
# Runs every step against the stand-in server. Checks the code runs; the numbers say nothing about real models,
# because the stand-in's "embeddings" are just hashed words (so dense search behaves like keyword search).
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tests/mock_llm_server.py 8765 & PID=$!
trap "kill $PID" EXIT
sleep 1
export LLM_BASE_URL=http://localhost:8765/v1
for s in step1_why_hybrid step2_bm25 step3_fusion step4_eval step5_qdrant step6_filters; do
  echo "################ $s"; python3 $s.py
done
for s in solutions/ex*.py; do [ -e "$s" ] && { echo "################ $s"; python3 "$s"; }; done
if [ -e bugs/check_bugs.py ]; then echo "################ bugs (expect FAILs until fixed)"; python3 bugs/check_bugs.py; fi
echo ALL OK
