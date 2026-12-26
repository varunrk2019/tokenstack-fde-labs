"""Step 6. Cost to serve, worked from tokens, and three ways to charge for it. All prices are EXAMPLES."""
import pricing as P
from pricing import inr

per_turn_usd = (P.IN_PER_TURN * P.PRICE_IN + P.OUT_PER_TURN * P.PRICE_OUT) / 1e6
print(f"one turn: {P.IN_PER_TURN:,} in x ${P.PRICE_IN}/M + {P.OUT_PER_TURN} out x ${P.PRICE_OUT}/M = ${per_turn_usd:.5f}")
conv = P.cost_per_conversation_inr()
print(f"one conversation: {P.TURNS} turns, +20% overhead, at ₹{P.USD_INR:.0f}/$ = ₹{conv:.2f}")
vol = 12_000
print(f"a month: {vol:,} x ₹{conv:.2f} = {inr(vol * conv)} in model costs\n")

team_week = 2 * 1_20_000                        # two FDEs, internal loaded cost per week (example)
print("Charging for the 8-week pilot:")
print(f"  our cost:            8 weeks x {inr(team_week)} = {inr(8 * team_week)}")
print(f"  fixed fee ₹18,00,000: margin {inr(18_00_000 - 8 * team_week)} (a deliberate investment to win production)")
print(f"  time and materials at ₹1,80,000 per person-week: {inr(8 * 2 * 1_80_000)}, margin {inr(8 * 2 * 1_80_000 - 8 * team_week)}\n")

print("Charging for production (monthly):")
run = vol * conv + 1_50_000
for name, revenue in [("per conversation ₹12", vol * 12), ("platform fee ₹3,50,000", 3_50_000), ("per resolved query ₹40 (35% resolved)", int(vol * 0.35) * 40)]:
    print(f"  {name:38} revenue {inr(revenue):>10}  cost {inr(run):>10}  margin {(revenue - run) / revenue:6.0%}")
print(f"""
At {vol:,} conversations the costs are {inr(run)} a month, so any price per
conversation under ₹{run / vol:.2f} loses money. Most of that is the fixed platform cost: at 40,000 a month it drops to ₹{(40_000 * conv + 1_50_000) / 40_000:.2f}. Price for the volume you'll really see, with a minimum fee.
Outcome pricing lines your incentives up with the customer's, but you carry the risk: the number that decides your
revenue must be measured the same way by both sides, agreed in writing.""")
