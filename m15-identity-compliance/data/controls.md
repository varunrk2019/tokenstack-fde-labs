# Controls map: what auditors ask for, and where it lives in this system (not legal advice)

| Framework item | What it asks | In this system | Evidence to hand over |
|---|---|---|---|
| SOC 2 CC6.1 (logical access) | access restricted to authorised users | SSO token checks (step 1) | config, test results |
| SOC 2 CC6.3 (role-based access) | access based on roles, least privilege | RBAC matrix, deny by default (step 2) | the signed-off matrix |
| SOC 2 CC7.2 (monitoring) | anomalies detected and acted on | audit log + alerts (step 4, lab 11) | alert rules, incident tickets |
| SOC 2 CC8.1 (change management) | changes authorised, tested, approved | CI with eval gate, canary (lab 13) | pipeline runs, approvals |
| HIPAA 164.312(a)(1) access control | unique user ids, emergency access, auto logoff | SSO, short-lived tokens (steps 1, 3) | IdP settings |
| HIPAA 164.312(b) audit controls | record and examine activity on health data | hash-chained audit log (step 4) | log samples, retention setting |
| DPDP Act: notice and consent | process for the stated purpose with consent | consent check before processing (step 6) | consent records |
| DPDP Act: erasure | erase when consent is withdrawn or purpose is served | erasure across all stores (step 5) | erasure reports |
| DPDP Act: security safeguards and breach notice | reasonable safeguards; report breaches | guards (lab 9), runbook (lab 13) | runbook, contact list |
