"""Step 1. Read 12 request letters and extract the fields with the model, checked by a schema. A letter that fails the
schema goes to a person; it never flows on with guessed values."""
import glob, os, json
import pa
HERE = os.path.dirname(os.path.abspath(__file__))
ok, held = {}, []
for f in sorted(glob.glob(os.path.join(HERE, "data", "requests", "*.txt"))):
    try:
        r = pa.extract(open(f).read()); ok[r.patient_id] = r
    except Exception as e:
        held.append((os.path.basename(f), str(e).splitlines()[0]))
for pid, r in ok.items():
    print(f"{pid}  CPT {r.procedure_code}  {r.diagnosis_code:7}  therapy: {str(r.conservative_therapy):10}  red flags: {r.red_flags}")
print(f"\n{len(ok)} extracted, {len(held)} held for a person" + "".join(f"\n  HELD {n}: {e}" for n, e in held))
json.dump({k: v.model_dump() for k, v in ok.items()}, open(os.path.join(HERE, "data", "extracted.json"), "w"), indent=1)
