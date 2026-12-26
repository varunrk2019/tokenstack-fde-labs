"""Exercise 1 solution: how often does a GOOD release get rolled back if you check every hour instead of once per stage?
200 simulated rollouts of a release with exactly the old error rate."""
import random
import _path  # noqa: F401
from step6_canary import worse, HOURLY, STAGES, HOURS_PER_STAGE


def false_alarm(check_every_hour, trials=200, err=0.01):
    bad = 0
    for t in range(trials):
        r = random.Random(1000 + t); stop = False
        for share in STAGES[:-1]:
            n_new = n_old = e_new = e_old = 0
            for _ in range(HOURS_PER_STAGE):
                k = int(HOURLY * share)
                n_new += k; e_new += sum(r.random() < err for _ in range(k))
                n_old += HOURLY - k; e_old += sum(r.random() < err for _ in range(HOURLY - k))
                if check_every_hour and n_new >= 100 and worse(e_new, n_new, e_old, n_old): stop = True; break
            if stop or (not check_every_hour and worse(e_new, n_new, e_old, n_old)): bad += 1; break
    return bad / trials


a, b = false_alarm(False), false_alarm(True)
print(f"good release rolled back: once per stage {a:.1%}, every hour {b:.1%}")
print("Each extra look is another chance for noise to cross the line. Fix the number of looks, or use a sequential")
print("test designed for repeated looks.")
