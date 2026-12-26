"""Exercise 1: smarter end of turn. Use a short silence rule, but if the words so far don't contain an order
number yet, keep listening for a longer silence. Quick replies when the caller is done; patience when not."""
import glob, os
import _path
from voice import AUDIO, load, vad, frame_db, parse_order_id, stt

SHORT, LONG = 600, 900
for p in sorted(glob.glob(os.path.join(AUDIO, "u*.wav"))):
    a = load(p)
    db = frame_db(a); loud = [i for i, d in enumerate(db) if d > -35]
    s0, s1 = loud[0] * 0.02, loud[-1] * 0.02 + 0.02
    _, end = vad(a, end_silence_ms=SHORT)
    full = stt(p).split()
    spoken_by = max(0.0, min(1.0, (end - SHORT / 1000 - s0) / (s1 - s0)))      # share of the speech heard so far
    partial = " ".join(full[: round(len(full) * spoken_by)])
    expects_id = os.path.basename(p) != "u5_yes.wav"                          # in a real call: did we just ask for it?
    rule = f"{SHORT} ms"
    if expects_id and parse_order_id(partial) is None:
        _, end = vad(a, end_silence_ms=LONG); rule = f"{LONG} ms (no order number yet)"
    cut = end - (LONG if "no order" in rule else SHORT) / 1000 < s1 - 0.05
    print(f"{os.path.basename(p):16} {rule:28} turn ends {end:.2f} s  {'CUT OFF' if cut else 'complete'}")
print("\nWith 600 ms alone, u2 and u4 were cut off (step 2). Here they wait; the others still answer after 600 ms.")
print("Production systems use a small turn-detection model on the words for the same idea.")
