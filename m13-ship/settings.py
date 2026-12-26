"""Configuration from environment variables, checked at start-up. Fail fast and loudly on missing settings;
never print secrets."""
import os
from dataclasses import dataclass, fields


@dataclass(frozen=True)
class Settings:
    llm_base_url: str
    llm_model: str
    llm_api_key: str
    refunds_enabled: bool
    request_timeout_s: float
    max_input_chars: int

    def safe_dict(self):
        return {f.name: ("***" + getattr(self, f.name)[-4:] if f.name.endswith("_key") and getattr(self, f.name) else getattr(self, f.name)) for f in fields(self)}


def load(env=os.environ):
    missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not env.get(k)]
    if missing:
        raise SystemExit(f"missing required settings: {', '.join(missing)}")
    return Settings(llm_base_url=env["LLM_BASE_URL"], llm_model=env["LLM_MODEL"], llm_api_key=env.get("LLM_API_KEY", ""),
                    refunds_enabled=env.get("REFUNDS_ENABLED", "false").lower() == "true",
                    request_timeout_s=float(env.get("REQUEST_TIMEOUT_S", "20")), max_input_chars=int(env.get("MAX_INPUT_CHARS", "2000")))
