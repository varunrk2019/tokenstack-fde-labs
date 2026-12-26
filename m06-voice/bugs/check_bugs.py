"""Each check prints PASS once you fix the bug in the matching file. All four FAIL as shipped. No model needed."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
from voice import load, AUDIO


def check(name, ok, why):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {why}")


from b1_vad import frame_db
db = frame_db(load(os.path.join(AUDIO, "u1_late.wav")))
loud = (db > -35).sum()
check("b1_vad", loud > 50, f"{loud} frames above -35 dB in a 5.9 s call with about 4 s of speech (expect 100+)")

from b2_wer import wer
r = wer("o r d one zero zero four", "o r d one")
check("b2_wer", abs(r - 3 / 7) < 1e-9, f"3 words dropped from 7: got {r:.3f}, want 3/7 = 0.429")

from b3_digits import spoken_digits
got = [spoken_digits(x) for x in ["one oh oh one", "one zero zero for", "one zero zero six"]]
check("b3_digits", got == ["1001", "1004", "1006"], f"got {got}")

from b4_history import history_after_barge_in
reply = "Your cable is late. I added a credit. It arrives Friday."
h = history_after_barge_in(reply, 3.0, 9.0)
check("b4_history", "Friday" not in h and h.startswith("Your cable"), f"history = {h!r}; the caller heard only the first third")
