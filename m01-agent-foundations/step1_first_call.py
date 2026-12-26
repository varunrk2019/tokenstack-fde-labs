"""Step 1: one model call. See roles, tokens and temperature with your own eyes."""
from common.llm import chat, ask, usage_line

print("== A. Roles: the system message sets the rules, the user message asks ==")
msgs = [{"role": "system", "content": "You are a terse assistant. Answer in one sentence."},
        {"role": "user", "content": "What is an AI agent?"}]
print(chat(msgs).content)
print(usage_line())

print("\n== B. Temperature 0: same question three times ==")
for i in range(3):
    print(f"  {i+1}.", ask("Give one name for a coffee shop run by robots. Reply with the name only.", temperature=0))

print("\n== C. Temperature 1.0: same question three times ==")
for i in range(3):
    print(f"  {i+1}.", ask("Give one name for a coffee shop run by robots. Reply with the name only.", temperature=1.0))

print("\n== D. The model has no memory between calls ==")
print(ask("My name is Asha. Just say hello."))
print(ask("What is my name?"))
print("  -> The second call knows nothing. Memory is only what YOU send in messages.")
print("\n" + usage_line())
