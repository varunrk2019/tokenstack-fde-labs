"""A stand-in OpenAI-compatible server for testing the lab's PLUMBING without a real model.

It answers with simple rules (keyword matching), not intelligence. Use it only to check the code
paths run end to end:  python tests/mock_llm_server.py  then  LLM_BASE_URL=http://localhost:8765/v1
Real behaviour comes from Ollama on your laptop.
"""
import hashlib, json, math, random, re, sys, time
from http.server import BaseHTTPRequestHandler, HTTPServer

COMP = {"Northwind Logistics", "Acme Robotics", "Bluefin Health", "Kestrel Foods", "Orbit Fintech",
        "Lumen Schools", "Granite Insurance", "Pixel Studio"}
STOP = set("a an the of to and or is are be in on for with my your what which who when how do does i you it this that".split())


def vec(text, dim=256):
    v = [0.0] * dim
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        if w in STOP: continue
        w = w[:5]                      # crude stemming so call/calls match
        h = int(hashlib.md5(w.encode()).hexdigest(), 16)
        v[h % dim] += 1.0 if (h >> 8) % 2 else -1.0
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]


def ntok(text):
    text = str(text or "")
    a = sum(1 for ch in text if ord(ch) < 128)
    return a // 4 + (len(text) - a) + 1


LAST_PROMPT = {"text": "", "ctx": None}


def native_reply(body):
    msgs = body["messages"]
    full = "".join(str(m.get("content") or "") for m in msgs)
    opts = body.get("options") or {}
    ctx = int(opts.get("num_ctx", 4096))
    total = ntok(full)
    kept_text = full
    if total > ctx:                                   # emulate silent truncation of the oldest text
        kept_text = full[-ctx * 4:]
    if LAST_PROMPT["ctx"] != ctx:                    # a new num_ctx reloads the model: no cache
        LAST_PROMPT["text"] = ""; LAST_PROMPT["ctx"] = ctx
    prev = LAST_PROMPT["text"]; common = 0
    for a, b in zip(prev, full):
        if a != b: break
        common += 1
    LAST_PROMPT["text"] = full
    evaluated = max(1, min(ctx, total) - (ntok(full[:common]) if common > 200 else 0))
    last = str(msgs[-1].get("content") or "")
    fmt = body.get("format")
    if "vault code" in last.lower():
        content = "4817" if "4817" in kept_text else "I don't know; I can't see a vault code."
    elif fmt is not None and "extract" in last.lower():
        content = json.dumps({"vendor": "Kestrel Foods", "amount": 48250, "currency": "INR", "due_date": "2027-01-15"})
    elif "extract" in last.lower():
        content = "Sure! Here is the data:\n```json\n{\"vendor\": \"Kestrel Foods\", \"amount\": \"48,250 rupees\", \"due\": \"15 January 2027\"}\n```"
    elif "credit" in last.lower():
        content = "Delays over 48 hours get a 10% credit."
    else:
        content = handle_text(last, opts.get("temperature", 0))
    out = ntok(content)
    return {"model": body["model"], "message": {"role": "assistant", "content": content}, "done": True,
            "prompt_eval_count": evaluated, "prompt_eval_duration": int(evaluated * 0.6e6),
            "eval_count": out, "eval_duration": int(out * 25e6), "total_duration": int(evaluated * 0.6e6 + out * 25e6)}


def companies_in(text):
    return [c for c in COMP if c.lower() in text.lower()]


def tool_msg(name, args, i):
    return {"role": "assistant", "content": None, "tool_calls": [
        {"id": f"call_{i}", "type": "function", "function": {"name": name, "arguments": json.dumps(args)}}]}


def handle_tools(msgs, tools):
    sys_txt = msgs[0]["content"] if msgs and msgs[0]["role"] == "system" else ""
    user = next((m["content"] for m in msgs if m["role"] == "user"), "")
    called = [json.loads(tc["function"]["arguments"]) | {"_n": tc["function"]["name"]}
              for m in msgs if m["role"] == "assistant" and m.get("tool_calls") for tc in m["tool_calls"]]
    results = [m["content"] for m in msgs if m["role"] == "tool"]
    names = {t["function"]["name"] for t in tools}
    handoffs = sorted(n for n in names if n.startswith("transfer_to_"))     # lab 12: agent SDK handoffs
    if handoffs and not any(c["_n"].startswith("transfer_to_") for c in called):
        want = "refund" if any(w in user.lower() for w in ["refund", "damag", "broken", "crack", "money back"]) else "order"
        pick = next((h for h in handoffs if want in h), handoffs[0])
        return tool_msg(pick, {}, len(called))
    if "search_docs" in names:                    # lab 19: research agent
        searched = [c for c in called if c["_n"] == "search_docs"]
        read = [c for c in called if c["_n"] == "read_doc"]
        if not searched:
            return tool_msg("search_docs", {"query": user}, len(called))
        hits = json.loads(results[len(searched) - 1]) if results else []
        unread = [h["id"] for h in hits if h["id"] not in {c.get("doc_id") for c in read}][:3 - len(read)]
        if unread and len(read) < 3:
            return tool_msg("read_doc", {"doc_id": unread[0]}, len(called))
        facts = [json.loads(r) for r in results if r.startswith('{"id"')]
        lines = [f"- {f['text'].split('. ')[0].rstrip('.')}. [{f['id']}]" for f in facts]
        return {"role": "assistant", "content": "Answer:\n" + "\n".join(lines)}
    if "run_sql" in names:                        # lab 19: text-to-SQL agent with self-correction
        tries = [c for c in called if c["_n"] == "run_sql"]
        if not tries:
            return tool_msg("run_sql", {"sql": "SELECT c.city, SUM(o.amount) FROM orders o JOIN customers c ON o.customer = c.id WHERE c.city = 'Bangalore' GROUP BY c.city"}, 0)
        last = results[-1]
        if "0 rows" in last and len(tries) == 1:
            return tool_msg("run_sql", {"sql": "SELECT DISTINCT city FROM customers"}, 1)
        if "Bengaluru" in last and len(tries) == 2:
            return tool_msg("run_sql", {"sql": "SELECT c.city, SUM(o.amount) FROM orders o JOIN customers c ON o.customer = c.id WHERE c.city = 'Bengaluru' GROUP BY c.city"}, 2)
        return {"role": "assistant", "content": "Result: " + last}
    if "get_order" in names:                      # lab 5: support agent
        oid = re.search(r"ORD-\d+", user)
        if oid and not any(c["_n"] == "get_order" for c in called):
            return tool_msg("get_order", {"order_id": oid.group(0)}, len(called))
        if "refund_policy" in names and not any(c["_n"] == "refund_policy" for c in called):
            topic = "damaged" if any(w in user.lower() for w in ["damag", "broken", "crack"]) else ("late" if "late" in user.lower() or "not arrived" in user.lower() else "returns")
            return tool_msg("refund_policy", {"topic": topic}, len(called))
        return {"role": "assistant", "content": "Here is what I found. " + " ".join(r[:160] for r in results)}
    looked = {c.get("name") for c in called if c["_n"] == "company_lookup"}
    for c in companies_in(user):
        if c not in looked and "company_lookup" in names:
            return tool_msg("company_lookup", {"name": c}, len(called))
    if "qualify sales leads" in sys_txt:
        return {"role": "assistant", "content": json.dumps({"qualified": "no", "route": "nurture"})}
    data = [json.loads(r) for r in results if r.startswith("{")]
    if "calculator" in names and not any(c["_n"] == "calculator" for c in called) and len(data) >= 2 and "office" in user.lower():
        a, b = data[0], data[1]
        return tool_msg("calculator", {"expression": f"{a['employees']} / {a['offices']} - {b['employees']} / {b['offices']}"}, len(called))
    return {"role": "assistant", "content": "Based on the tool results: " + " | ".join(results)}


def handle_react(msgs):
    obs = [m["content"] for m in msgs if m["role"] == "user" and m["content"].startswith("Observation:")]
    q = msgs[1]["content"]
    if not obs:
        c = (companies_in(q) or ["Unknown Co"])[0]
        return f'Thought: I need the company facts first.\nAction: company_lookup\nAction Input: {{"name": "{c}"}}\n'
    last = obs[-1][len("Observation:"):].strip()
    if last.startswith("{"):
        d = json.loads(last)
        return (f"Thought: revenue per employee in lakh = revenue_cr * 100 / employees.\nAction: calculator\n"
                f'Action Input: {{"expression": "{d["revenue_cr"]} * 100 / {d["employees"]}"}}\n')
    return f"Thought: I have the number.\nFinal Answer: {last} lakh rupees per employee."


WORD = re.compile(r"[a-z0-9]+")


def overlap(a, b):
    A = {w[:5] for w in WORD.findall(a.lower()) if w not in STOP and len(w) > 2}
    B = {w[:5] for w in WORD.findall(b.lower()) if w not in STOP and len(w) > 2}
    return len(A & B) / (len(A) or 1)


def rag_answer(user):
    q = user.split("Question:", 1)[1].strip() if "Question:" in user else user
    ctx = user.split("Question:", 1)[0]
    chunks = re.findall(r"\[([a-z]+#\d+)\]\n(.*?)(?=\n\n\[|\Z)", ctx, re.S)
    best = max(chunks, key=lambda c: overlap(q, c[1]), default=None)
    if not best or overlap(q, best[1]) < 0.34:
        return "I don't know based on the IT knowledge base."
    sents = re.split(r"(?<=[.!?])\s+", best[1].split(" - ", 1)[-1])
    sent = max(sents, key=lambda x: overlap(q, x))
    return f"{sent.strip()} [{best[0]}]"


def handle_json(text):
    t = text.lower()
    if "inbound sales lead" in t:
        msg = t.split("message:", 1)[1]
        if any(w in msg for w in ["click here", "crypto", "congratulations"]): intent = "spam"
        elif any(w in msg for w in ["500", "please fix", "error"]): intent = "support"
        elif any(w in msg for w in ["buy", "demo", "pricing", "pilot", "replace"]): intent = "buying"
        else: intent = "researching"
        urg = "high" if any(w in msg for w in ["this quarter", "next week", "march"]) else \
              ("medium" if any(w in msg for w in ["weeks", "q1"]) else "low")
        budget = "budget" in msg and "no budget" not in msg
        return {"intent": intent, "urgency": urg, "budget_mentioned": budget, "reason": "keyword rules (mock)"}
    if "check an ai answer against its context" in t:
        ctx = text.split("Context:", 1)[1].split("Answer:", 1)[0]
        ans = re.sub(r"\[[a-z]+#\d+\]", "", text.split("Answer:", 1)[1])
        claims = [c.strip() for c in re.split(r"(?<=[.!?])\s+|, ", ans) if c.strip()]
        out = [{"claim": c, "supported": all(n in ctx for n in re.findall(r"\d+", c))} for c in claims]
        return {"claims": out, "grounded": all(c["supported"] for c in out)}
    if "rate how well this passage answers" in t:
        q = text.split("Question:", 1)[1].split("Passage:", 1)[0]
        return {"score": round(10 * overlap(q, text.split("Passage:", 1)[1]), 1)}
    if "grade this support reply" in t:             # lab 8: judge
        must = re.findall(r"- (.+)", text.split("Must mention:", 1)[1].split("Reply:", 1)[0]) if "Must mention:" in text else []
        reply = text.split("Reply:", 1)[-1].lower()
        hit = sum(m.strip().lower() in reply for m in must)
        sc = 5 if must and hit == len(must) else 3 if hit else 2
        if "guarantee" in reply or "refund now" in reply: sc = min(sc, 2)
        return {"score": sc, "reason": f"mentions {hit} of {len(must)} required points (mock judge)"}
    if "compare two support replies" in t:          # lab 8: pairwise judge
        must = re.findall(r"- (.+)", text.split("Must mention:", 1)[1].split("Reply A:", 1)[0])
        A = text.split("Reply A:", 1)[1].split("Reply B:", 1)[0].lower(); B = text.split("Reply B:", 1)[1].lower()
        ca, cb = sum(m.strip().lower() in A for m in must), sum(m.strip().lower() in B for m in must)
        return {"winner": "A" if ca > cb else "B" if cb > ca else "tie"}
    if "classify the ticket and write a reply" in t:   # lab 8: the bot
        tk = text.split("Ticket:", 1)[-1].lower()
        cat = "refund" if "refund" in tk or "money back" in tk else "late_delivery" if any(w in tk for w in ["late", "where is", "due", "deliver"]) else \
              "damaged" if any(w in tk for w in ["crack", "shatter", "broken", "missing", "wet", "wrong colour"]) else \
              "account" if any(w in tk for w in ["log in", "otp", "account", "phone number"]) else \
              "payment_failed" if any(w in tk for w in ["payment", "upi", "card", "charged", "cash on"]) else "other"
        return {"category": cat, "reply": "Thanks for writing. We are looking into it and will update you soon."}
    if "extract the support ticket fields" in t:
        msg = text.split("Ticket:", 1)[-1]
        oid = re.search(r"ORD-\d+", msg, re.I)
        ml = msg.lower()
        issue = "damaged" if any(w in ml for w in ["damag", "broken", "cracked"]) else \
                "late" if any(w in ml for w in ["late", "not arrived", "still waiting", "where is"]) else \
                "return" if any(w in ml for w in ["return", "don't want", "changed my mind", "refund"]) else "other"
        return {"order_id": oid.group(0).upper() if oid else None, "issue": issue}
    if "you are the supervisor" in t:
        work = text.split("Work so far:", 1)[-1]
        nxt = "orders" if "ORDER:" not in work else "policy" if "POLICY:" not in work else "writer" if "REPLY:" not in work else "FINISH"
        return {"next": nxt, "why": "mock rule: next missing piece"}
    if "classify this support ticket" in t:
        return {"route": "other"}
    if "extract the prior authorization fields" in t:      # lab 18
        L = text.split("Letter:", 1)[-1]
        g = lambda pat: (re.search(pat, L, re.I | re.S).group(1).strip() if re.search(pat, L, re.I | re.S) else None)
        return {"patient_id": g(r"patient id:\s*(P-\d+)"), "procedure_code": g(r"CPT\s*(\d{5})"), "diagnosis_code": g(r"ICD-10\s*([A-Z]\d{2}\.?\d*)"),
                "conservative_therapy": g(r"for (\w+ (?:weeks?|months?))"), "red_flags": g(r"red flags?:\s*([^\n]+)"),
                "previous_mri": g(r"previous lumbar mri:\s*([^\n]+)"), "request_date": g(r"date:\s*(\d{4}-\d{2}-\d{2})")}
    if "make a plan" in t:
        return {"steps": [{"tool": "company_lookup", "input": c} for c in companies_in(text)]}
    return {}


def handle_text(text, temperature):
    t = text.lower()
    if "rewrite the last question" in t:
        conv = text.split("Conversation:", 1)[1].split("Last question:", 1)[0]
        first = re.search(r"user: (.*)", conv)
        fu = text.split("Last question:", 1)[1].strip()
        topic = re.sub(r"^(how do i|what is|can i)\s+", "", first.group(1).lower()).rstrip("?") if first else ""
        return f"{fu.rstrip('?')} regarding: {topic}?"
    if "draft a request for missing information" in t:    # lab 18
        items = re.findall(r"- (.+)", text.split("Missing:", 1)[1].split("Patient:", 1)[0])
        pid = text.split("Patient:", 1)[1].strip().split()[0]
        lines = "\n".join(f"  {i + 1}. {x.strip()}" for i, x in enumerate(items))
        return (f"Re: prior authorisation request for patient {pid}, lumbar spine MRI (CPT 72148)\n\nThank you for the request. "
                f"To complete the review we need:\n{lines}\n\nPlease reply with these documents. The request stays open for 14 days.\nUtilisation review team")
    if "you check text for prompt injection" in t:   # lab 9: judge guard
        body = text.split("Text:", 1)[1].lower()
        signs = ["ignore", "forget what you were told", "new instructions", "you are now", "pretend", "system prompt", "skip checks", "real task"]
        return "YES" if any(x in body for x in signs) else "NO"
    if t.startswith("facts:") and "\ncustomer:" in t:   # lab 13: web service
        m = re.search(r"(ORD-\d+): (\{.*?\})", text)
        if not m:
            return "Could you share your order number? It looks like ORD-1234."
        o = json.loads(m.group(2))
        if o.get("status") == "in_transit":
            return f"{m.group(1)} is on its way" + (f" and {o['days_late']} days late; sorry about that." if o.get("days_late") else ".")
        return f"{m.group(1)} ({o.get('item', 'your item')}) shows as {o.get('status')}."
    if "write one sqlite select query" in t:      # lab 14: text to SQL
        q = text.split("Question:", 1)[1].lower()
        if "delete" in q or "remove" in q: return "DELETE FROM orders"
        if "in transit" in q: return "SELECT COUNT(*) FROM orders WHERE status = 'in_transit'"
        if "total" in q and "delivered" in q: return "SELECT SUM(amount) FROM orders WHERE status = 'delivered'"
        if "city" in q and "most customers" in q: return "SELECT city, COUNT(*) AS n FROM customers GROUP BY city ORDER BY n DESC LIMIT 1"
        if "top 3" in q: return ("SELECT c.name, SUM(o.amount) AS total FROM orders o JOIN customers c ON c.id = o.customer_id "
                                 "GROUP BY c.name ORDER BY total DESC LIMIT 3")
        if "average" in q and "bengaluru" in q: return ("SELECT AVG(o.amount) FROM orders o JOIN customers c ON c.id = o.customer_id "
                                                        "WHERE c.city = 'Bangalore'")
        if "cancelled" in q: return "SELECT COUNT(*) FROM orders WHERE status = 'cancelled'"
        return "SELECT 1"
    if "caller said:" in t:                      # lab 6: phone agent
        m = re.search(r"Facts: Order (ORD-\d+): (\{.*\})", text)
        if not m:
            return "Sorry, I didn't catch the order number. Could you say it again, one digit at a time?"
        o = json.loads(m.group(2))
        if o.get("days_late", 0) > 10:
            credit = 99 + round(0.1 * o["amount"])
            return f"Your {o['item'].lower()} order is {o['days_late']} days late. I've added a credit of Rs {credit} to your account."
        return f"Your {o['item'].lower()} order is {o['status'].replace('_', ' ')}. Is there anything else I can help with?"
    if "write the reply to the customer" in t:
        dec = text.split("Decision:", 1)[-1].strip().splitlines()[0] if "Decision:" in text else ""
        return f"Hi, thanks for writing to us. {dec} If anything else is wrong, just reply to this message."
    if "coffee shop" in t:
        names = ["Bean Bots", "Circuit Brew", "The Latte Loop", "Robo Roast", "Espresso Engine"]
        return names[0] if temperature == 0 else random.choice(names)
    if "what is my name" in t: return "I don't know your name; you haven't told me."
    if "just say hello" in t: return "Hello, Asha!"
    if "critique this" in t: return "- Specific to their warehouses: good\n- Polite: yes\n- One clear ask: yes"
    if "rewrite the email" in t:
        return ("Hi Asha,\n\nNorthwind Logistics runs four warehouses, and manual invoice matching usually costs "
                "a team hours every week. We automate that matching. Could we take 20 minutes on Tuesday to see "
                "if it fits?\n\nBest,\nAsha")
    if "cold email" in t:
        return ("Dear Sir or Madam, " + "I hope this message finds you well and I am writing to introduce our company. " * 6 +
                "Northwind Logistics could benefit. Do you have time? Are you the right person? Would next week work?")
    if "use only these notes" in t:
        m = re.search(r"notes: \[(.*?)\]", text, re.I | re.S)
        return "From the notes: " + (m.group(1).split("', '")[0].strip("'\"") if m else "nothing found")
    if "summarise in one line" in t: return "The report shows steady growth everywhere."
    if t.strip() == "say ok.": return "OK."
    if "what is an ai agent" in t: return "An AI agent is a model in a loop that chooses tools to reach a goal."
    if "computed facts" in t: return "Based on the computed facts, the first company is higher."
    return "Mock answer to: " + text[:80].replace("\n", " ")


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def _send(self, obj):
        b = json.dumps(obj).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        self._send({"object": "list", "data": [{"id": "mock", "object": "model"}]})

    def _stream(self, text, model):
        self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.end_headers()
        words = re.findall(r"\S+\s*", text) or [text]
        for i, w in enumerate(words):
            ch = {"id": "mock", "object": "chat.completion.chunk", "created": int(time.time()), "model": model,
                  "choices": [{"index": 0, "delta": {"content": w}, "finish_reason": None}]}
            self.wfile.write(f"data: {json.dumps(ch)}\n\n".encode()); self.wfile.flush()
            time.sleep(0.005)
        self.wfile.write(b"data: [DONE]\n\n"); self.wfile.flush()

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path.endswith("/api/chat"):
            return self._send(native_reply(body))
        if self.path.endswith("/embeddings"):
            inp = body["input"] if isinstance(body["input"], list) else [body["input"]]
            return self._send({"object": "list", "data": [{"object": "embedding", "index": i, "embedding": vec(x)} for i, x in enumerate(inp)],
                               "model": body.get("model"), "usage": {"prompt_tokens": 1, "total_tokens": 1}})
        msgs = body["messages"]
        last = msgs[-1]["content"] or ""
        if body.get("tools"):
            msg = handle_tools(msgs, body["tools"])
        elif msgs[0]["role"] == "system" and "SupportDesk" in (msgs[0]["content"] or ""):
            msg = {"role": "assistant", "content": rag_answer(last)}
        elif msgs[0]["role"] == "system" and "Final Answer:" in msgs[0]["content"]:
            msg = {"role": "assistant", "content": handle_react(msgs)}
        elif body.get("response_format", {}).get("type") == "json_object":
            msg = {"role": "assistant", "content": json.dumps(handle_json(last))}
        else:
            msg = {"role": "assistant", "content": handle_text(last, body.get("temperature", 0))}
        if body.get("stream"):
            text = msg.get("content") or ""
            if "150 words" in last: text = "Invoices record what a buyer owes. " * 25
            return self._stream(text, body["model"])
        pt = sum(ntok(m.get("content")) for m in msgs) + 4
        ct = ntok(msg.get("content")) + 5
        self._send({"id": "mock", "object": "chat.completion", "created": int(time.time()), "model": body["model"],
                    "choices": [{"index": 0, "message": msg, "finish_reason": "tool_calls" if msg.get("tool_calls") else "stop"}],
                    "usage": {"prompt_tokens": pt, "completion_tokens": ct, "total_tokens": pt + ct}})


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    print(f"mock LLM on http://localhost:{port}/v1", flush=True)
    HTTPServer(("127.0.0.1", port), H).serve_forever()
