#!/usr/bin/env bash
# Lab 17 needs no model.
set -euo pipefail
cd "$(dirname "$0")/.."
for s in step1_status step2_adr step3_drift step4_incident step5_cost step6_outcome step7_handover; do
  echo "################ $s"; python3 $s.py
done
for s in solutions/ex*.py; do echo "################ $s"; python3 "$s"; done
echo "################ bugs (expect FAILs until fixed)"; python3 bugs/check_bugs.py
echo ALL OK
