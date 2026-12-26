"""Step 6. Writing for the ear: numbers, ids and confirmations. Small rules that decide whether a voice agent works."""
from voice import parse_order_id, speakable

print("Parsing what callers say:")
cases = [("o r d one zero zero four", "ORD-1004"), ("order one oh oh one", "ORD-1001"), ("ord-1006 please", "ORD-1006"),
         ("it's one zero zero for", "ORD-1004"), ("my order number is", None), ("one two", None)]
ok = 0
for said, want in cases:
    got = parse_order_id(said); ok += got == want
    print(f"   {said!r:30} -> {got!s:9} {'OK' if got == want else 'WRONG, want ' + str(want)}")
print(f"   {ok}/{len(cases)} right\n")

print("Turning screen text into speech text:")
for s in ["We refunded Rs 7,999 for ORD-1002.", "Your credit of ₹149 is ready.", "Returns & refunds take 5 days."]:
    print(f"   {s!r:42} -> {speakable(s)!r}")

oid = parse_order_id("o r d one zero zero four")
print("\nConfirm anything that costs money or is easy to mishear, digit by digit:")
print(f"   Agent: \"Just to check, that's order {' '.join(oid.split('-')[1])}?\"   Caller: \"Yes, that's right.\"")
print("Read back numbers, but don't make the caller confirm every small thing: each question adds a turn (2 to 4 s).")
