# Lab 4 bugs, explained

**b1_idf.** `log((N - df) / df)` is negative once a word is in more than half the chunks, and zero at exactly half. In the check's 4 chunks, 'vpn' is in 3: (4 - 3) / 3 = 0.333, ln 0.333 = -1.099, so matching 'vpn' pushes a chunk down. Fix: `log(1 + (N - df + 0.5) / (df + 0.5))`, which is always above 0: ln(1 + 1.5 / 3.5) = ln 1.429 = 0.357.

**b2_rrf.** Adding raw scores lets the bigger scale win. Cosine lives near 0 to 1 and BM25 near 0 to 10 here, so dense barely counts. Fix: use ranks, `1 / (k + rank)`. Then 'a' scores 1/61 + 1/63 = 0.03227 and 'c' scores 1/63 + 1/61 = 0.03227, a tie that the id breaks.

**b3_length.** The factor should be `1 - b + b * dl / avgdl`, so a chunk longer than average gets a factor above 1 and a smaller weight. The bug divides the other way round. In the check, the short chunk has 2 words and the average is 22 (2 + 62 + 2, divided by 3). The right factor is 0.25 + 0.75 * 2 / 22 = 0.318; the bug gives 0.25 + 0.75 * 22 / 2 = 8.5 and buries it.

**b4_postfilter.** Taking the top 4 and then removing forbidden chunks leaves 1 result when 3 of the top 4 are staff-only. Fix: filter first, then take k (`[c for c in ranked if allowed(c)][:k]`), or better, pass the filter to the database so forbidden chunks are never read.
