"""Step 7. Handover: the customer's team must run this without you. Score readiness and list what's missing before you
leave."""
CHECK = {
    "runbook covers the top 5 failure modes": True, "dashboards and alerts owned by their team": True,
    "on-call rota includes their engineers": False, "access: our accounts removed, theirs work": False,
    "ADRs and architecture diagram in their wiki": True, "eval set and CI gate run in their pipeline": True,
    "two of their engineers shipped a change alone": False, "cost dashboard with budget alert": True,
    "support contacts and escalation path agreed": True, "training done for all 40 agents": False,
}
ok = [k for k, v in CHECK.items() if v]; gaps = [k for k, v in CHECK.items() if not v]
print(f"handover readiness {len(ok)}/{len(CHECK)}")
for g in gaps: print("  GAP:", g)
print("""
The best test: their engineers ship a real change and handle a drill incident while you watch and don't touch the
keyboard. Plan two weeks of shadowing then reverse shadowing. Remove your own access on the last day and write that
down: an FDE who still has production access months later is a finding in their next audit.""")
