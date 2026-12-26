"""Step 5. Barge-in: the caller talks over the agent. Stop speaking at once, and remember only what they heard."""
import os
import numpy as np
from voice import AUDIO, load, frame_db, SR

agent = load(os.path.join(AUDIO, "agent_reply.wav"))
caller = load(os.path.join(AUDIO, "u5_yes.wav"))
agent_text = ("Thanks for calling ShopKart. I can see your cable order is twelve days late. I've added a credit of one hundred "
              "and forty-nine rupees to your account, and the courier says it will arrive by Friday.")
START = 3.0                                    # the caller starts talking 3 s into the agent's reply
mic = np.zeros(len(agent)); mic[int(START * SR): int(START * SR) + len(caller)] = caller[: len(mic) - int(START * SR)]
# Echo cancellation removes the agent's own voice from the microphone; here the mic holds only the caller.

db = frame_db(mic.astype("float32"))
run, detected = 0, None
for i, d in enumerate(db):
    run = run + 1 if d > -35 else 0
    if run >= 6:                               # 6 frames x 20 ms = 120 ms of speech: a real interruption, not a cough
        detected = (i + 1) * 0.02; break
first_loud = next(i for i, d in enumerate(db) if d > -35) * 0.02
print(f"Agent reply lasts {len(agent) / SR:.1f} s. The caller starts speaking at {first_loud:.2f} s;")
print(f"after 120 ms of speech the interruption is confirmed at {detected:.2f} s.")
heard_fraction = detected / (len(agent) / SR)
w = agent_text.split()
heard = " ".join(w[: int(len(w) * heard_fraction)])
print(f"Stop playback at {detected:.2f} s -> the caller heard about {heard_fraction:.0%} of the reply:")
print(f"   \"{heard} ...\"")
print("\nPut ONLY that into the conversation history. If the history says the agent mentioned Friday,")
print("the model will later say 'as I said, Friday' about something the caller never heard.")
print("Real systems use word timestamps from TTS instead of this proportional estimate.")
