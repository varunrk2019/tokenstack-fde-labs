"""Step 5. A customer asks for their data to be erased (a right under India's DPDP Act, the EU's GDPR and others).
Find and remove it from every store, and produce a report as proof. Legal holds and backups are noted, not ignored."""
import stores

data = stores.make()


def erase(cid):
    report = {}
    report["orders_db"] = len(data["orders_db"].pop(cid, []))
    report["conversations"] = len(data["conversations"].pop(cid, []))
    ks = [k for k, v in data["vector_index"].items() if v["customer"] == cid]
    for k in ks: del data["vector_index"][k]
    report["vector_index"] = len(ks)
    before = len(data["eval_golden_set"]); data["eval_golden_set"] = [g for g in data["eval_golden_set"] if g["customer"] != cid]
    report["eval_golden_set"] = before - len(data["eval_golden_set"])
    before = len(data["app_logs"]); data["app_logs"] = [l for l in data["app_logs"] if l["customer"] != cid]
    report["app_logs"] = before - len(data["app_logs"])
    ks = [k for k, v in data["llm_cache"].items() if v["customer"] == cid]
    for k in ks: del data["llm_cache"][k]
    report["llm_cache"] = len(ks)
    return report


rep = erase("C-07")
for store, n in rep.items(): print(f"   {store:16} removed {n}")
left = [s for s, v in data.items() if "C-07" in str(v)]
print(f"anything left for C-07? {left or 'no'}")
print("""
Two things a script can't decide: legal holds (tax and lending records may have to be kept for years; the law that
applies decides, ask the customer's counsel) and backups (usually aged out on their schedule, with the erasure
re-applied if one is restored). Write both into the report. Note the golden set and the cache: the easy-to-forget
copies. A model fine-tuned on the data is harder still: say so before anyone trains on personal data.""")
