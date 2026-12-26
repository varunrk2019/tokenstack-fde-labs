"""A small model gateway: the app asks for a logical model ('fast', 'smart'); config maps it to providers in order.
Same idea as LiteLLM or a cloud AI gateway, in 30 lines, so swapping providers is a config change."""
import time
from openai import OpenAI

ROUTES = {}            # logical name -> list of (label, base_url, model)


def configure(routes):
    ROUTES.clear(); ROUTES.update(routes)


def chat(logical, messages, **kw):
    errors = []
    for label, base_url, model in ROUTES[logical]:
        t0 = time.perf_counter()
        try:
            c = OpenAI(base_url=base_url, api_key="local", timeout=10, max_retries=0)
            r = c.chat.completions.create(model=model, messages=messages, **kw)
            return {"provider": label, "seconds": round(time.perf_counter() - t0, 3), "text": r.choices[0].message.content, "errors": errors}
        except Exception as e:
            errors.append(f"{label}: {type(e).__name__}")
    raise RuntimeError("all providers failed: " + "; ".join(errors))
