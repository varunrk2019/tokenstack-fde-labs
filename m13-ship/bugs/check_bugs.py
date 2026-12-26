"""Each check prints PASS once you fix the bug in the matching file. All four FAIL as shipped. No model needed."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))


def check(name, ok, why):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {why}")


from b1_ownership import facts_for
f = facts_for("Where is ORD-1004?", "C-01")
check("b1_ownership", all(x.get("customer") == "C-01" for x in f), f"C-01 asking about ORD-1004 gets {[x.get('customer') for x in f]}'s order")

from b2_ready import ready
def down(): raise ConnectionError("model endpoint down")
check("b2_ready", ready(lambda: None) is True and ready(down) is False, f"with the model down, ready() says {ready(down)}")

from b3_startup_log import startup_line
line = startup_line({"llm_model": "qwen2.5-7b", "llm_api_key": "sk-live-9f3k2l1m0abc"})
check("b3_startup_log", "9f3k2l1m0" not in line, f"logged: {line}")

df = open(os.path.join(HERE, "b4_dockerfile.txt")).read()
problems = [p for p, bad in [("unpinned base", ":latest" in df or re.search(r"^FROM [^:]+$", df, re.M)), ("runs as root", not re.search(r"^USER (?!root)", df, re.M)),
                             ("secret in image", re.search(r"(KEY|SECRET|PASSWORD)=", df))] if bad]
check("b4_dockerfile", not problems, f"problems: {problems}")
