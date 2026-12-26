"""Step 6. Permissions: filter BEFORE ranking, never after. A contractor may only see audience=all documents."""
from store import build, hybrid_query, audience_filter

h, client = build()
q = "Which laptop do engineers get and what if it is stolen?"
print(f"Q (asked by a contractor): {q}\n")

everyone = hybrid_query(h, client, q, k=4)
print("No filter     :", [c for c, _ in everyone])
staff_only = [c for c, _ in everyone if h.by_id[c]["audience"] != "all"]
print("  of these, staff-only documents the contractor must NOT see:", staff_only)

post = [c for c, _ in everyone if h.by_id[c]["audience"] == "all"]
print(f"\nPost-filter (rank top 4, then drop forbidden): {post}  -> {len(post)} results left")

pre = hybrid_query(h, client, q, k=4, flt=audience_filter("all"))
print(f"Pre-filter  (filter inside the search)      : {[c for c, _ in pre]}  -> {len(pre)} results")

print("\nPost-filtering can leave the model with nothing, or with weak chunks, and it means forbidden text")
print("was already fetched. Put the filter in the database query, on every side of the hybrid search.")
print("Look at the pre-filtered list: nothing in it answers the question. That is correct. Pair the filter with")
print("a minimum score (lab 3, exercise 1) so the assistant says it has no answer instead of using weak chunks.")
print("In a real system the filter comes from the signed-in user's groups, not from the question.")
