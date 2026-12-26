#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tests/mock_llm_server.py 8765 & PID=$!
trap "kill $PID" EXIT
sleep 1
export LLM_BASE_URL=http://localhost:8765/v1
for s in step1_plain step2_agents_sdk step3_handoffs step4_guardrails step5_compare step6_portable step7_cloud_map; do
  echo "################ $s"; python3 $s.py
done
for s in solutions/ex*.py; do echo "################ $s"; python3 "$s"; done
echo "################ bugs (expect FAILs until fixed)"; python3 bugs/check_bugs.py
echo ALL OK
