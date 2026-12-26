# Lab 18 bugs, explained

**b1_months.** "2 months" became 2 weeks, so a patient with 8.7 weeks of therapy would be asked for more documents. Units are where extraction bugs hide: convert explicitly and test each unit.

**b2_decide.** The system returned "deny". Under the policy (P5), only a clinician may deny. An automated denial of care is the most harmful mistake this system can make, and in many places it isn't allowed. The system refers.

**b3_window.** The window was 12 days, not 12 months. A repeat MRI from 6 months ago slipped through as "not recent". Name constants (`REPEAT_WINDOW_DAYS = 365`) and test the boundary.

**b4_letter.** "Denied" with a capital D passed the check. Compare in lower case, and treat the banned list as a test you also run in CI.
