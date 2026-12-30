"""Step 4. One full voice turn: audio -> end of turn -> STT -> order lookup -> caller check -> model reply (streamed) -> TTS.
Times each stage, because in voice the delay IS the user experience."""
import json, os, time
from voice import AUDIO, HERE, load, vad, stt, parse_order_id, speakable, sentences, tts
from common.llm import stream_chat
from caller_check import CallerCheck, order_facts

ORDERS = json.load(open(os.path.join(HERE, "data", "orders.json")))
wav = os.path.join(AUDIO, "u1_late.wav")
T = {}

t0 = time.time(); start, end = vad(load(wav), end_silence_ms=900); T["end-of-turn wait"] = 0.9
t = time.time(); text = stt(wav); T["speech to text"] = time.time() - t
oid = parse_order_id(text); order = ORDERS.get(oid)
# An order number is not proof of who is calling. The code goes to the phone on the account; here we play a customer who
# has that phone. Run  CALLER=stranger python3 step4_voice_turn.py  for someone who only knows the order number.
phone = {}; check = CallerCheck(send=phone.__setitem__); verified = False
if order:
    check.start(order["customer"])
    typed = phone[order["customer"]] if os.getenv("CALLER") != "stranger" else "not the code"
    verified = check.confirm(order["customer"], typed)
facts = order_facts(oid, order, verified) if order else "No order found; ask the caller to repeat the order number."
msgs = [{"role": "system", "content": "You are ShopKart's phone agent. Reply in at most two short sentences. Spoken style: no lists, no symbols. Use only the facts."},
        {"role": "user", "content": f"Caller said: {text}\nFacts: {facts}"}]

t = time.time(); first_token = None; reply = ""; first_sentence_done = None
for piece in stream_chat(msgs):
    if first_token is None:
        first_token = time.time() - t
    reply += piece
    if first_sentence_done is None and sentences(reply) and reply.rstrip()[-1:] in ".!?":
        first_sentence_done = time.time() - t           # we can start speaking now, not after the whole reply
T["model: first token"] = first_token or 0
T["model: first sentence"] = first_sentence_done or (time.time() - t)
first = sentences(reply)[0] if sentences(reply) else reply
t = time.time(); dur = tts(speakable(first), "/tmp/reply_first.wav"); T["TTS: first sentence"] = time.time() - t

print(f"Caller : {text}\nParsed : {oid}\nCheck  : {'one-time code matched' if verified else 'not verified, no order details shared'}\nAgent  : {reply}\nSpoken : {speakable(first)}  ({dur:.1f} s of audio)\n")
print("Stage timings for this run:")
for k, v in T.items():
    print(f"   {k:24} {v * 1000:7.0f} ms")
silence = T["end-of-turn wait"] + T["speech to text"] + T["model: first sentence"] + T["TTS: first sentence"]
print(f"   {'caller hears silence for':24} {silence * 1000:7.0f} ms  (end wait + STT + first sentence + its TTS)")
print("\nPeople notice gaps above about one second on a call. The biggest items are usually the end-of-turn wait and")
print("the model's first sentence. Start TTS on the first sentence while the model writes the rest.")
