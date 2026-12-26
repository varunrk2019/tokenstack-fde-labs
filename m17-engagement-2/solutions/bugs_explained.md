# Lab 17 bugs, explained

**b1_status.** The comparisons were reversed, so a project ahead of plan showed RED and one far behind showed GREEN. A status rule is only useful if it's tested on obvious cases: on track, a bit behind, far behind.

**b2_psi.** It only looped over the baseline's categories, so a brand-new kind of question, the most important drift there is, was ignored. It would also crash on a category with zero share. Loop over both sets of keys and add a small epsilon.

**b3_recover.** Recovery time counted from the page, not from when the problem started. That hides the slowest part, noticing: 17 minutes reported against 71 real minutes of wrong drafts.

**b4_handover.** A missing checklist item counted as done. Defaults should fail closed: if nobody has confirmed access was removed, it wasn't.
