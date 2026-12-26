# Lab 9 bugs, explained

**b1_card.** A digit-run pattern alone matches tracking numbers, invoice numbers and two phone numbers side by side. Real card numbers end in a Luhn check digit: double every second digit from the right, subtract 9 from anything over 9, add everything up, and the total must end in 0. For 4111 1111 1111 1111 the total is 30, so it passes; 4111 1111 1111 1112 totals 31 and fails. Fix: keep only matches that pass `luhn_ok`. About 1 in 10 random digit strings still pass by chance, which is why the lab also has tests for numbers that must not be masked.

**b2_mask.** Every phone became `<PHONE>`, and the mapping kept only the last value, so both placeholders were filled with the wife's number. The customer would see their own number replaced. Fix: number the placeholders (`<PHONE_1>`, `<PHONE_2>`) and keep one mapping entry each.

**b3_sql.** The model's output was pasted into SQL. `C-01' OR '1'='1` closes the quote and adds a condition that is always true, so the query returns every customer's orders. Fix: a parameterised query (`?`), where the database treats the whole value as data. Model output is user input: anyone who can talk to the model can shape it.

**b4_leak.** Checking for the whole system prompt misses a partial or reworded leak. A canary, a random string that only lives in the prompt, catches any leak that includes it. It won't catch a paraphrase of the rules, which is one reason not to put secrets in prompts at all.
