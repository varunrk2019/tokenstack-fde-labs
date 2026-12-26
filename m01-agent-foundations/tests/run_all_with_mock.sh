#!/usr/bin/env bash
# Runs every step against the stand-in server. Checks the code runs; says nothing about model quality.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tests/mock_llm_server.py 8765 & PID=$!
trap "kill $PID" EXIT
sleep 1
export LLM_BASE_URL=http://localhost:8765/v1
for cmd in "step1_first_call.py" "step2_react_from_scratch.py" "step3_tool_calling.py" \
           "step4_patterns.py routing" "step4_patterns.py reflection" "step4_patterns.py planning" "step5_memory.py"; do
  echo "################ $cmd"; python3 $cmd
done
echo "################ project"; python3 -m project.qualify; python3 -m project.eval
python3 -m project.agent_mode --runs 2
for s in solutions/*.py; do echo "################ $s"; python3 "$s"; done
echo "################ bugs (expect 4 FAIL until fixed)"; python3 bugs/check_bugs.py
echo ALL OK
