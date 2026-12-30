#!/usr/bin/env bash
# Runs every step with stand-ins: the mock model server, STT that reads .mock.txt files, and a tone for TTS.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tests/mock_llm_server.py 8765 & PID=$!
trap "kill $PID" EXIT
sleep 1
export LLM_BASE_URL=http://localhost:8765/v1 STT_BACKEND=mock TTS_BACKEND=mock
for s in step1_audio step2_vad step3_stt step4_voice_turn step4b_caller_check step5_barge_in step6_spoken_format; do
  echo "################ $s"; python3 $s.py
done
for s in solutions/ex*.py; do [ -e "$s" ] && { echo "################ $s"; python3 "$s"; }; done
if [ -e bugs/check_bugs.py ]; then echo "################ bugs (expect FAILs until fixed)"; python3 bugs/check_bugs.py; fi
echo ALL OK
