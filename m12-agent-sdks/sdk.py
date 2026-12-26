"""Point the OpenAI Agents SDK at any OpenAI-compatible server (Ollama, vLLM, the stand-in) instead of OpenAI's own."""
import os
from openai import AsyncOpenAI
from agents import OpenAIChatCompletionsModel, set_tracing_disabled
from common.llm import BASE_URL, MODEL

set_tracing_disabled(True)          # the SDK's default tracing sends spans to OpenAI; off for local and customer data
client = AsyncOpenAI(base_url=BASE_URL, api_key=os.getenv("LLM_API_KEY", "ollama"))
model = OpenAIChatCompletionsModel(model=MODEL, openai_client=client)
