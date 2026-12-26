"""Exercise 1 solution: monthly cost of the same support bot in English vs Hindi, from measured token counts.
Edit TOKENS with your step 1 numbers. Prices are EXAMPLE prices per million tokens."""
TOKENS = {"English": 12, "Hindi": 40}          # replace with your measured counts for the sample sentence
PRICE_IN, PRICE_OUT = 0.15, 0.60
CHATS, TURNS, IN_PER_TURN_EN, OUT_PER_TURN_EN = 50_000, 6, 1500, 200
for lang, t in TOKENS.items():
    k = t / TOKENS["English"]
    tin = CHATS * TURNS * IN_PER_TURN_EN * k
    tout = CHATS * TURNS * OUT_PER_TURN_EN * k
    cost = tin * PRICE_IN / 1e6 + tout * PRICE_OUT / 1e6
    print(f"{lang:8s} x{k:.2f} tokens -> {tin/1e6:6.0f}M in + {tout/1e6:5.0f}M out = ${cost:,.0f} per month")
