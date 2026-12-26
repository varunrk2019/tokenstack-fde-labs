"""Step 6. Purpose and place: process personal data only for purposes the person agreed to, and only in the regions
the contract allows. Checked in code before any model call."""
CONSENT = {"C-01": {"support"}, "C-02": {"support", "marketing"}, "C-03": set()}
ALLOWED_REGIONS = {"IN": {"in-mumbai", "in-hyderabad"}, "EU": {"eu-frankfurt"}}
MODELS = [("in-mumbai", "self-hosted 8B"), ("us-east", "hosted large model"), ("eu-frankfurt", "hosted mid model")]


def plan(cid, purpose, residency):
    if purpose not in CONSENT.get(cid, set()):
        return f"STOP: no consent from {cid} for {purpose}"
    for region, model in MODELS:
        if region in ALLOWED_REGIONS[residency]:
            return f"ok: {purpose} for {cid} on {model} in {region}"
    return "STOP: no model in an allowed region"


for args in [("C-01", "support", "IN"), ("C-01", "marketing", "IN"), ("C-02", "marketing", "IN"), ("C-03", "support", "IN"), ("C-02", "support", "EU")]:
    print(f"{str(args):32} {plan(*args)}")
print("""
The US-hosted model is never chosen for Indian or EU data here, though it's on the list, because the contract says
where data may go. Some processing may rest on grounds other than consent (the DPDP Act calls some of them
legitimate uses). Which rules apply (DPDP, GDPR, RBI or sector rules) is a legal question for the customer's
counsel; your job is to make whatever they decide enforceable in code and visible in the audit log.""")
