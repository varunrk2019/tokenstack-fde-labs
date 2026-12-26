# Lab 19 bugs, explained

**b1_repeat.** The repeat check compared whole calls, including the call id, which is new every time. So nothing ever repeated, and a stuck agent looped until the step cap. Compare the tool name and arguments only.

**b2_cites.** It accepted any citation that exists in the corpus, not only documents the agent read. That lets an agent cite D5 without ever opening it, which is exactly how made-up facts get a respectable-looking source.

**b3_guard.** "Starts with SELECT" isn't a guard: `SELECT 1; DROP TABLE orders` starts with SELECT. Reject semicolons and write keywords, and use a read-only connection anyway.

**b4_split.** It judged a change on the training examples it was made from, so memorising them always "improves". Decide on a validation set, and keep the test set for the final number only.
