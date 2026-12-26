"""Step 3. Settings come from the environment, are checked at start-up, and never appear in logs in full."""
import settings

try:
    settings.load({"LLM_MODEL": "qwen2.5:3b"})
except SystemExit as e:
    print("start-up refused:", e)
s = settings.load({"LLM_BASE_URL": "http://vllm.internal:8000/v1", "LLM_MODEL": "qwen2.5-7b", "LLM_API_KEY": "sk-live-9f3k2l1m0abc"})
print("logged at start-up:", s.safe_dict())
print("""
Rules: one image for every environment, with settings from the environment; secrets from a secret store
(Vault, AWS Secrets Manager, Kubernetes secrets), never in the image, the repo or the logs; refuse to start if a
required setting is missing rather than failing on the first customer request.""")
