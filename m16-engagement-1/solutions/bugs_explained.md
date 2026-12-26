# Lab 16 bugs, explained

**b1_payback.** Payback divided the build cost by the gross saving and forgot the running cost. 5.1 months looks great and is wrong; with ₹2,14,260 a month of running costs it's 8.0. Always net off what it costs to run.

**b2_pert.** A plain average gives the worst case as much weight as the likely case, pushing estimates up for wide tasks and hiding the real shape. The three-point (PERT) formula weights the likely value four times: (best + 4 x likely + worst) / 6.

**b3_sample.** The formula needs z squared. With z once, you'd plan 100 test questions when 196 are needed for ±5%, and your "90%" could really be anywhere from 83% to 97%.

**b4_lint.** It checked the deliverable's name for a number instead of its acceptance criterion, so "assistant v2: it works well" passed. The acceptance criterion is what you'll argue about at the end; that's where the number must be.
