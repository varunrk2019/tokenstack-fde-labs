"""Exercise 2: WER vs the metric that matters. Same WER can mean 'fine' or 'wrong order looked up'."""
import _path
from voice import wer, parse_order_id

ref = "hi where is my order it's o r d one zero zero four"
variants = {
    "filler word wrong": "hi where's my order it's o r d one zero zero four",
    "four heard as for": "hi where is my order it's o r d one zero zero for",
    "one digit wrong": "hi where is my order it's o r d one zero zero five",
    "digit dropped": "hi where is my order it's o r d one zero four",
}
print(f"{'case':20} {'WER':>6}  order id   right?")
for name, hyp in variants.items():
    rate, _, _ = wer(ref, hyp); oid = parse_order_id(hyp)
    print(f"{name:20} {rate:6.1%}  {oid!s:9}  {'yes' if oid == 'ORD-1004' else 'NO'}")
print("\nThe last three all have WER 7.7% (1 error in 13 words). One is harmless; two send the agent to the wrong order or none.")
print("The 'filler word' case has the WORST WER ('where is' heard as 'where's' counts as 2 errors, 15.4%) and is completely harmless.")
print("Report task metrics (order id accuracy, intent accuracy) next to WER, and read back ids before acting.")
