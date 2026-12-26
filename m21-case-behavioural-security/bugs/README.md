# Bug hunt
Each folder holds one file with one planted bug. Copy it over the original (keep a backup), run
`python3 -m pytest -q tests`, read which test fails, find the bug, fix it.
- b1_coverage: the score can go above 100%.
- b2_spoken: story lengths look 50% too long.
- b3_case: "PROMPT INJECTION" is not found.
