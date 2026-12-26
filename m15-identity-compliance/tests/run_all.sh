#!/usr/bin/env bash
# Lab 15 needs no model at all.
set -euo pipefail
cd "$(dirname "$0")/.."
for s in step1_sso step2_rbac step3_delegation step4_audit step5_erasure step6_consent_residency step7_controls; do
  echo "################ $s"; python3 $s.py
done
for s in solutions/ex*.py; do echo "################ $s"; python3 "$s"; done
echo "################ bugs (expect FAILs until fixed)"; python3 bugs/check_bugs.py
echo ALL OK
