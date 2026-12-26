"""Step 5. The pipeline every change goes through: lint, unit tests, the eval gate, then build. Same stages locally
(ci_local.py) and in GitHub Actions (.github/workflows/ci.yml)."""
import subprocess, sys, os
r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "ci_local.py")], capture_output=True, text=True)
print(r.stdout or r.stderr)
print("A real model in CI: run the eval gate against it nightly or before a release, not on every push, and keep")
print("the stand-in or recorded runs (lab 8) for fast, free checks on every pull request.")
