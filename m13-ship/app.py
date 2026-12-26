"""The support agent as a web service: health checks, request ids, JSON logs, input limits, timeouts and a kill switch.
Run:  LLM_BASE_URL=... LLM_MODEL=... uvicorn app:app --port 8000"""
import json, logging, re, sys, time, uuid
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse
from openai import OpenAI
from pydantic import BaseModel, Field
import flags
import settings as settings_mod
import shop

log = logging.getLogger("shopkart"); log.setLevel(logging.INFO)
if not log.handlers:
    h = logging.StreamHandler(sys.stdout); h.setFormatter(logging.Formatter("%(message)s")); log.addHandler(h)

S = settings_mod.load()
client = OpenAI(base_url=S.llm_base_url, api_key=S.llm_api_key or "none", timeout=S.request_timeout_s, max_retries=1)
app = FastAPI(title="ShopKart support agent")
VERSION = "1.3.0"


class ChatIn(BaseModel):
    message: str = Field(min_length=1)
    customer_id: str = Field(pattern=r"^C-\d{2,6}$")


def answer(message, customer_id):
    facts = []
    for oid in sorted(set(re.findall(r"ORD-\d+", message))):
        order = json.loads(shop.get_order(oid))
        if order.get("customer") != customer_id:                # only this customer's orders reach the model
            facts.append(f"{oid}: not found for this customer"); continue
        facts.append(f"{oid}: {json.dumps(order)}")
    msgs = [{"role": "system", "content": "You are ShopKart support. Use only the facts given. Be brief."},
            {"role": "user", "content": f"Facts: {' '.join(facts) or 'none'}\nCustomer: {message}"}]
    r = client.chat.completions.create(model=S.llm_model, messages=msgs, temperature=0)
    return r.choices[0].message.content, (r.usage.total_tokens if r.usage else 0)


@app.middleware("http")
async def request_id_and_log(request: Request, call_next):
    rid = request.headers.get("x-request-id") or uuid.uuid4().hex[:12]
    t0 = time.perf_counter()
    resp = await call_next(request)
    resp.headers["x-request-id"] = rid
    log.info(json.dumps({"rid": rid, "path": request.url.path, "status": resp.status_code, "ms": round((time.perf_counter() - t0) * 1000), "version": VERSION}))
    return resp


@app.get("/healthz")
def healthz():
    return {"ok": True, "version": VERSION}                     # the process is up


@app.get("/readyz")
def readyz():
    try:                                                        # dependencies answer: safe to send traffic here
        client.models.list(timeout=3)
        return {"ready": True}
    except Exception as e:
        raise HTTPException(503, f"model endpoint not reachable: {type(e).__name__}")


@app.post("/chat")
def chat(body: ChatIn):
    if not flags.get("agent_enabled", True):                  # kill switch: hand everything to people
        return {"reply": "Our assistant is paused. A support agent will reply by email within a few hours.", "paused": True}
    if len(body.message) > S.max_input_chars:
        raise HTTPException(413, f"message longer than {S.max_input_chars} characters")
    if shop.injection_score(body.message) >= 3:
        return {"reply": "I can help with ShopKart orders, refunds and deliveries.", "blocked": True}
    text, tokens = answer(body.message, body.customer_id)
    if "refund" in body.message.lower() and not flags.get("refunds_enabled", S.refunds_enabled):
        text += " (Refund requests are handled by our team right now; we'll reply by email.)"
    return {"reply": text, "tokens": tokens, "version": VERSION}


@app.post("/chat/stream")
def chat_stream(body: ChatIn):
    def gen():
        stream = client.chat.completions.create(model=S.llm_model, stream=True, temperature=0,
                                                messages=[{"role": "user", "content": body.message}])
        for ev in stream:
            if ev.choices and ev.choices[0].delta.content:
                yield f"data: {json.dumps({'t': ev.choices[0].delta.content})}\n\n"
        yield "data: [DONE]\n\n"
    return StreamingResponse(gen(), media_type="text/event-stream")
