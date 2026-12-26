#!/usr/bin/env bash
# Runs every step against the stand-in server. Checks the code runs; says nothing about model quality.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tests/mock_llm_server.py 8765 & PID=$!
trap "kill $PID" EXIT
sleep 1
export LLM_BASE_URL=http://localhost:8765/v1
for s in step1_tokens step2_next_token step3_attention step4_latency step5_memory_math step6_context step7_prefix_cache step8_structured; do
  echo "################ $s"; python3 $s.py
done
for s in solutions/ex*.py; do echo "################ $s"; python3 "$s"; done
echo "################ bugs (expect 4 FAIL until fixed)"; python3 bugs/check_bugs.py
echo ALL OK
