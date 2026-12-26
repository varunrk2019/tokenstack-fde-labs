"""Step 6. Permissions must travel with the data. Each document carries the groups allowed to read it, copied from
the source system; the search filters by the user's groups. When the source changes a permission, the index must
change too, or people keep seeing what they no longer may."""
docs = {"HR-001": {"text": "Salary bands for 2027", "groups": {"hr"}},
        "ENG-01": {"text": "On-call rota for payments", "groups": {"eng", "support"}},
        "ALL-01": {"text": "Holiday calendar 2027", "groups": {"everyone"}},
        "FIN-07": {"text": "Q4 revenue forecast", "groups": {"finance", "leadership"}}}
index = {k: {"text": v["text"], "groups": set(v["groups"])} for k, v in docs.items()}
users = {"meena (support)": {"support", "everyone"}, "arjun (finance)": {"finance", "everyone"}}


def search(user_groups, idx):
    return [k for k, d in idx.items() if d["groups"] & user_groups]


for u, g in users.items():
    print(f"{u:16} can find {search(g, index)}")

docs["FIN-07"]["groups"] = {"leadership"}                       # finance loses access to the forecast in the source system
print("\nsource change: FIN-07 is now leadership only")
print(f"arjun, index not synced:  {search(users['arjun (finance)'], index)}   <- still sees FIN-07")
for k, v in docs.items(): index[k]["groups"] = set(v["groups"])  # the permission sync (same change feed as step 4)
print(f"arjun, after ACL sync:    {search(users['arjun (finance)'], index)}")
print("""
Rules: filter in the search query, before ranking and before the model sees anything (lab 4 showed why filtering
after ranking returns too few results); sync permission changes at least as fast as content changes; and for very
sensitive sources, check permissions again against the source at answer time.""")
