#!/usr/bin/env bash
# Steps here need only numpy. The stand-in server is started for consistency with the other labs.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tests/mock_llm_server.py 8765 & PID=$!
trap "kill $PID" EXIT
sleep 1
export LLM_BASE_URL=http://localhost:8765/v1
for s in step1_choose_model step2_memory_math step3_quantize step4_dataset step5_finetune step6_distill step7_decide; do
  echo "################ $s"; python3 $s.py
done
for s in solutions/ex*.py; do echo "################ $s"; python3 "$s"; done
echo "################ bugs (expect FAILs until fixed)"; python3 bugs/check_bugs.py
echo ALL OK
