# Lab 6 bugs, explained

**b1_vad.** Audio samples swing above and below zero, so their plain average is close to 0 for speech and silence alike: every frame looks silent. Fix: root mean square, `sqrt(mean(x**2))`, which measures energy. Example: samples +0.3 and -0.3 average 0, but their RMS is 0.3, which is 20 x log10(0.3) = -10.5 dB.

**b2_wer.** WER divides errors by the number of words in the reference (what was really said). Dividing by what the STT heard punishes dropped words twice: 3 deletions in a 7-word reference is 3/7 = 0.43, but 3/4 = 0.75 with the bug. Insertions can even push the buggy number down.

**b3_digits.** Callers say "oh" for zero, and STT writes homophones such as "for" for four. Without those, "one oh oh one" parses as "1". Fix: add them to the map. Then read the number back before acting, because "for" can also be a real word.

**b4_history.** If the caller interrupts at 3 s of a 9 s reply, they heard about a third. Keeping the full reply makes the model refer later to things the caller never heard. Fix: keep only the heard part (better: use word timestamps from TTS) and mark it as interrupted.
