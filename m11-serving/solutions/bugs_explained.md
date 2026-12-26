# Lab 11 bugs, explained

**b1_littles.** Little's law, L = λW, needs matching units. 2 requests/s x 6,000 ms is 12,000 only if you forget that a second is 1,000 ms. The right answer is 2 x 6 s = 12 requests in flight. Unit slips like this are the most common capacity-planning mistake.

**b2_retry.** A 400, 401 or 404 means the request itself is wrong; sending it again gets the same answer and adds load. Retry only what can succeed later: 429 (slow down, and respect any Retry-After header) and 5xx server errors or timeouts. Make the call idempotent first if it changes anything (lab 5).

**b3_breaker.** A breaker that never half-opens never recovers: after one bad minute the backend is skipped forever. After the cool-down, let one request through; success closes the breaker, failure opens it again.

**b4_verify.** Checking file sizes catches truncated copies, not changed bytes. A flipped byte or a swapped file of the same size passes. Compare the SHA-256 of the content against the manifest the customer's security team approved.
