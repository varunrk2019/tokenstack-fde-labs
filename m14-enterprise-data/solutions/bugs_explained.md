# Lab 14 bugs, explained

**b1_date.** `%m/%d/%Y` reads 03/11/2026 as 11 March. Indian exports are usually day first. Worse, a wrong guess often parses without error (any day up to 12), so the mistake is silent. Agree the format with the data owner, and check the spread of dates after loading.

**b2_amount.** Removing only the first comma turns '1,23,456.00' into '123,456.00', which `float` refuses. Remove all grouping commas, but only after checking the string is a number (so '1,2,3' or '12-34' don't sneak through).

**b3_watermark.** With `>`, a row committed later with the same timestamp as the watermark is never picked up. Use `>=` and de-duplicate, or better, a monotonically increasing change id or the database log (Debezium).

**b4_sqlguard.** "Starts with SELECT" lets `SELECT 1; DELETE FROM orders` through. Allow one statement only, block write keywords, and run as a database user that can only read, and only the approved tables, so the database refuses the rest even when the text check misses it (step 2b shows six ways it does).
