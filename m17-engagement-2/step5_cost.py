"""Step 5. The monthly cost review: spend against budget, a forecast for month end, and finding the spike. All prices
are examples."""
BUDGET = 70_000
DAILY = [2150] * 9 + [2180, 2140, 2160, 9800, 9750, 2170, 2190] + [2200] * 7          # rupees per day, 23 days so far
DAYS_IN_MONTH = 31
spent = sum(DAILY)
base = sorted(DAILY)[len(DAILY) // 2]
forecast = spent + base * (DAYS_IN_MONTH - len(DAILY))
print(f"spent {len(DAILY)} days: ₹{spent:,}; median day ₹{base:,}; forecast ₹{forecast:,} vs budget ₹{BUDGET:,}")
spikes = [(i + 1, d) for i, d in enumerate(DAILY) if d > 2 * base]
for day, d in spikes:
    print(f"  day {day}: ₹{d:,}, {d / base:.1f}x a normal day")
print("""
By feature on day 13: drafting ₹2,050, summaries ₹180, retries ₹7,570. A tool kept timing out and the agent retried
the whole conversation up to 8 times. Fix: cap retries at 2, retry the tool not the conversation, and alert when a
day passes 2x the median. Show the customer the spike and the fix before they find it on their invoice.""")
