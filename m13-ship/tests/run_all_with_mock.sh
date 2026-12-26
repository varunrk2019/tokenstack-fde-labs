#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tests/mock_llm_server.py 8765 & PID=$!
trap "kill $PID" EXIT
sleep 1
export LLM_BASE_URL=http://localhost:8765/v1 LLM_MODEL=mock
echo '{"refunds_enabled": true, "agent_enabled": true}' > data/flags.json
for s in step1_api step2_streaming step3_settings step4_container step5_ci step6_canary step7_runbook; do
  echo "################ $s"; python3 $s.py
done
for s in solutions/ex*.py; do echo "################ $s"; python3 "$s"; done
echo "################ bugs (expect FAILs until fixed)"; python3 bugs/check_bugs.py
echo ALL OK
