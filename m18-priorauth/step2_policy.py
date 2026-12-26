"""Step 2. Find the policy clauses that apply to a request. With five short clauses a keyword search is enough; with a
200-page policy you'd use the hybrid search from module 4. Every recommendation cites clause ids."""
import re
import pa
clauses = pa.policy_clauses()


def search(query, k=3):
    q = set(re.findall(r"[a-z0-9.]+", query.lower()))
    scored = sorted(clauses.items(), key=lambda kv: -len(q & set(re.findall(r"[a-z0-9.]+", kv[1].lower()))))
    return [cid for cid, _ in scored[:k]]


for q in ["ICD-10 M54.16 radiculopathy covered?", "physiotherapy 3 weeks enough?", "suspected cauda equina urgent", "previous lumbar MRI 12 months"]:
    print(f"{q:42} -> {search(q)}")
print("\nThe policy text is the source of truth. Code encodes it in step 3, and each check names its clause, so a reviewer can verify.")
