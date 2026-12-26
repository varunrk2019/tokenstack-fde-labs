"""Step 3. Speech to text, and measuring it with word error rate (WER)."""
import glob, os
from voice import AUDIO, stt, wer, parse_order_id

total_err = total_words = 0
for p in sorted(glob.glob(os.path.join(AUDIO, "u*.wav"))):
    ref = open(p[:-4] + ".txt").read().strip()
    hyp = stt(p)
    rate, errs, n = wer(ref, hyp)
    total_err += errs; total_words += n
    print(f"{os.path.basename(p)}\n   heard: {hyp}\n   WER {errs}/{n} = {rate:.1%}   order id parsed: {parse_order_id(hyp)}")
print(f"\nOverall WER = {total_err}/{total_words} = {total_err / total_words:.1%}")
print("WER counts every word the same. For this agent, one wrong digit in the order number matters more than")
print("five wrong filler words, so also measure 'order id correct' (step 6 and exercise 1).")
