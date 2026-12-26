"""Step 2. When has the caller finished? Voice activity detection plus an end-of-turn rule.
Wait too little and you cut people off mid-sentence; wait too long and the agent feels slow."""
import glob, os
from voice import AUDIO, load, vad, frame_db

files = sorted(glob.glob(os.path.join(AUDIO, "u*.wav")))
print("How long the caller's speech really lasts (last loud frame):")
true_end = {}
for p in files:
    db = frame_db(load(p)); idx = [i for i, d in enumerate(db) if d > -35]
    true_end[p] = idx[-1] * 0.02 + 0.02
    print(f"   {os.path.basename(p):16} speech ends at {true_end[p]:.2f} s")

for wait in (300, 600, 900):
    print(f"\nEnd of turn after {wait} ms of silence:")
    for p in files:
        start, end = vad(load(p), end_silence_ms=wait)
        cut = end is not None and end - wait / 1000 < true_end[p] - 0.05
        reply_delay = end - true_end[p] if end and not cut else None
        status = "CUT OFF mid-turn" if cut else f"ok, agent can start {reply_delay * 1000:.0f} ms after the last word"
        print(f"   {os.path.basename(p):16} turn ends at {end:.2f} s  -> {status}")
print("\nPeople pause 0.4 to 0.7 s between sentences. Silence alone can't tell a pause from the end.")
print("Fixes: wait longer when the sentence looks unfinished (no order number yet), or use a turn-detection model.")
