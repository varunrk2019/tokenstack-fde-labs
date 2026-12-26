#!/usr/bin/env bash
# Runs every step against the stand-in model server. Checks the code runs; says nothing about model quality.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tests/mock_llm_server.py 8765 & PID=$!
trap "kill $PID" EXIT
sleep 1
export LLM_BASE_URL=http://localhost:8765/v1
for s in step1_tool_design step2_mcp_server step3_mcp_client step4_agent_over_mcp step5_security step6_a2a step7_skills; do
  echo "################ $s"; python3 $s.py
done
for s in solutions/ex*.py; do [ -e "$s" ] && { echo "################ $s"; python3 "$s"; }; done
if [ -e bugs/check_bugs.py ]; then echo "################ bugs (expect FAILs until fixed)"; python3 bugs/check_bugs.py; fi
echo ALL OK
