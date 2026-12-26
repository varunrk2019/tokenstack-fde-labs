#!/usr/bin/env bash
# Each planted bug must make the tests fail.
cd "$(dirname "$0")/.."; ok=1
for b in bugs/b*/; do f=$(ls $b | head -1); t=$(mktemp -d); cp -r *.py data my solutions tests $t/; cp $b$f $t/$f
  if (cd $t && python3 -m pytest -q -p no:cacheprovider tests >/dev/null 2>&1); then echo "NOT CAUGHT $b"; ok=0; else echo "caught $b"; fi; rm -rf $t; done
[ $ok = 1 ] && echo ALL BUGS CAUGHT
