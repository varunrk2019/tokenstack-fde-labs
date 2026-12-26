"""Step 4. Check the Dockerfile against the rules a customer's platform team will check. Building it needs Docker,
which this lab doesn't assume; the commands are printed at the end."""
import os, re
here = os.path.dirname(os.path.abspath(__file__))
df = open(os.path.join(here, "Dockerfile")).read()
ign = open(os.path.join(here, ".dockerignore")).read()
req = open(os.path.join(here, "requirements.txt")).read()
checks = [
    ("base image pinned to a version", bool(re.search(r"^FROM \S+:\d", df, re.M)) and ":latest" not in df),
    ("dependencies pinned with ==", all("==" in l for l in req.split("\n") if l.strip())),
    ("runs as a non-root user", bool(re.search(r"^USER (?!root)\S+", df, re.M))),
    ("health check defined", "HEALTHCHECK" in df),
    ("no secrets baked in", not re.search(r"(API_KEY|SECRET|PASSWORD)\s*=", df)),
    (".env and tests kept out of the image", ".env" in ign and "tests" in ign),
    ("app code copied after dependencies (faster rebuilds)", df.index("requirements.txt") < df.index("COPY app.py")),
]
for name, ok in checks:
    print(f"{'PASS' if ok else 'FAIL'}  {name}")
print("""
On your Mac with Docker Desktop (not tested here):
   docker build -t shopkart-agent:1.3.0 .
   docker run --rm -p 8000:8000 -e LLM_BASE_URL=http://host.docker.internal:11434/v1 -e LLM_MODEL=qwen2.5:3b shopkart-agent:1.3.0
   curl -s localhost:8000/healthz""")
