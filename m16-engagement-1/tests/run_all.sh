#!/usr/bin/env bash
# Lab 16 needs no model.
set -euo pipefail
cd "$(dirname "$0")/.."
for s in step1_discovery step2_value step3_prioritise step4_metrics step5_estimate step6_pricing step7_sow; do
  echo "################ $s"; python3 $s.py
done
for s in solutions/ex*.py; do echo "################ $s"; python3 "$s"; done
echo "################ bugs (expect FAILs until fixed)"; python3 bugs/check_bugs.py
echo ALL OK
