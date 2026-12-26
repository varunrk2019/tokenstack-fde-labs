#!/usr/bin/env bash
# Runs every step against the stand-in server. Checks the code runs; says nothing about model quality.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tests/mock_llm_server.py 8765 & PID=$!
trap "kill $PID" EXIT
sleep 1
export LLM_BASE_URL=http://localhost:8765/v1
for s in step1_chunking step2_embed_search step3_answer step4_eval_retrieval step5_groundedness step6_rerank step7_multiturn step8_langchain; do
  echo "################ $s"; python3 $s.py
done
for s in solutions/ex*.py; do [ -e "$s" ] && { echo "################ $s"; python3 "$s"; }; done
if [ -e bugs/check_bugs.py ]; then echo "################ bugs (expect FAILs until fixed)"; python3 bugs/check_bugs.py; fi
echo ALL OK
