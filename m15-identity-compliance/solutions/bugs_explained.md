# Lab 15 bugs, explained

**b1_audience.** Without an audience check, a valid token the same identity provider issued for another app (payroll, HR) works on yours. Anyone who can sign in to any app at the company could replay their token here. Check `aud` every time.

**b2_default.** "Allow if we don't know the tool" means every new tool, or a tool name the model invents, is open to everyone. Deny by default; add each tool to the permission map on purpose.

**b3_chain.** If the hash doesn't include the previous entry's hash, each entry stands alone: someone can delete or reorder entries and every hash still checks out. With the chain, an edited entry no longer matches its own hash, and recomputing that hash breaks the link in the next entry. The chain can't show a cut-off end or a full rewrite: keep the newest hash somewhere the app can't write.

**b4_erase.** The obvious stores were cleared, but the customer's text was still in the vector index, the eval golden set and the response cache. Keep a register of every place personal data lands, and make the erasure job go through all of it, with a report.
