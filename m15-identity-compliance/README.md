# Lab 15: Identity and compliance

The questions every bank, hospital and large company asks before an AI system goes live: who is this user, what may they do, what can the agent do on their behalf, can you prove what happened, can you delete someone's data, and are you allowed to process it at all? You build a small, working answer to each.

**Time:** about 2 hours. **Needs:** Python 3.10+ only. No model, no network.

This lab is about engineering controls. Which laws and standards apply, and how, is for the customer's legal and compliance teams; nothing here is legal advice.

## Run
```bash
cd m15-identity-compliance
bash tests/run_all.sh          # or run each step below
```

## Steps and checkpoints
| Step | Run | You should see |
|---|---|---|
| 1 SSO tokens | `python3 step1_sso.py` | 1 token accepted; expired, wrong-app, forged and wrong-issuer tokens rejected |
| 2 Roles | `python3 step2_rbac.py` | a yes/no matrix; the admin can't approve refunds; the EU user can't read an Indian order; Ravi can approve Meena's request but not one Ravi made |
| 3 Acting on behalf | `python3 step3_delegation.py` | a 120-second token for one tool; a second tool refused; expired after 5 minutes |
| 4 Audit log | `python3 step4_audit.py` | 4 entries intact, then the edit found at entry 2, then at entry 3 once entry 2's hash is recomputed; a deleted last entry found only with the kept hash |
| 5 Erasure | `python3 step5_erasure.py` | the customer removed from 6 stores, including the golden set and cache |
| 6 Consent and residency | `python3 step6_consent_residency.py` | no consent, no processing; the US model never picked for Indian data |
| 7 Controls map | `python3 step7_controls.py` | SOC 2, HIPAA and DPDP items mapped to steps and evidence |

**Checkpoint questions:**
1. Step 1: why check the audience? (Otherwise a token issued for another company app works on yours.)
2. Step 3: what does a scoped, short-lived token protect against? (A fooled agent can't use one user's sign-in for other tools or for long.)
3. Step 5: which two stores are easiest to forget? (The eval golden set and caches; also fine-tuned models.)

## Bugs to find (`python3 bugs/check_bugs.py`, all 4 FAIL until fixed)
- `b1_audience.py`: another app's token works here.
- `b2_default.py`: an unknown tool is allowed.
- `b3_chain.py`: the audit log can be edited without detection.
- `b4_erase.py`: the customer is still in three stores.
Answers: `solutions/bugs_explained.md`.

## Stretch tasks
1. Break-glass emergency access with a reason, a time limit, an alert and an audit entry (solution: `solutions/ex1_break_glass.py`).
2. A quarterly access review that flags risky role combinations and stale accounts (solution: `solutions/ex2_access_review.py`).
3. Replace `idp.py` with a real provider: create a free developer tenant (Okta, Auth0 or Entra ID), and verify its RS256 tokens with PyJWT and the JWKS URL. Not tested here.

## What was tested
All steps, bugs and solutions run end to end on Linux with Python 3.11 (`bash tests/run_all.sh`). Not tested: real identity providers, macOS.
