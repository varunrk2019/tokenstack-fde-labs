#!/usr/bin/env bash
# Runs every step against the stand-in server. Checks the code runs; says nothing about model quality.
set -uo pipefail
cd "$(dirname "$0")/.."
python3 tests/mock_llm_server.py 8765 & PID=$!
trap "kill $PID" EXIT
sleep 1
export LLM_BASE_URL=http://localhost:8765/v1
for s in step1_dataset step2_code_checks step3_llm_judge step4_compare step5_tracing; do
  echo "################ $s"; python3 $s.py || exit 1
done
echo "################ step6_ci_gate (v2, then v1)"; python3 step6_ci_gate.py v2; echo "exit code $?"; python3 step6_ci_gate.py v1; echo "exit code $?"
echo "################ step7_online"; python3 step7_online.py || exit 1
for s in solutions/ex*.py; do [ -e "$s" ] && { echo "################ $s"; python3 "$s" || exit 1; }; done
if [ -e bugs/check_bugs.py ]; then echo "################ bugs (expect FAILs until fixed)"; python3 bugs/check_bugs.py; fi
echo ALL OK
