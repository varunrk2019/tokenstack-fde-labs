"""Step 7. Air-gapped install: many banks and hospitals run models on networks with no internet.
Package everything on a connected machine, write a checksum manifest, carry it across, verify before installing."""
import json, os, shutil, tempfile
from airgap import make_manifest, verify

bundle = tempfile.mkdtemp(prefix="bundle_")
os.makedirs(os.path.join(bundle, "model")); os.makedirs(os.path.join(bundle, "wheels"))
open(os.path.join(bundle, "model", "weights-00001.gguf"), "wb").write(os.urandom(200_000))      # stand-ins for real files
open(os.path.join(bundle, "model", "tokenizer.json"), "w").write('{"vocab": "..."}')
open(os.path.join(bundle, "wheels", "openai-1.50.0-py3-none-any.whl"), "wb").write(os.urandom(20_000))
man = make_manifest(bundle)
json.dump(man, open(os.path.join(bundle, "MANIFEST.json"), "w"), indent=1)
print("Manifest written on the connected side:")
for e in man["files"]:
    print(f"   {e['path']:40} {e['bytes']:>8,} bytes  sha256 {e['sha256'][:16]}...")

print("\nOn the air-gapped side, before installing:")
print("   verify:", verify(bundle, json.load(open(os.path.join(bundle, "MANIFEST.json")))) or "all files match")
with open(os.path.join(bundle, "model", "weights-00001.gguf"), "r+b") as f:
    f.seek(1000); f.write(b"\x00")                                  # one byte changed in transit
print("   after one byte changed in transit:", verify(bundle, man))
shutil.rmtree(bundle)
print("""
The real commands (connected machine, then the closed network):
   pip download -r requirements.txt -d wheels/ --platform manylinux2014_x86_64 --python-version 3.11 --only-binary=:all:
   pip install --no-index --find-links wheels/ -r requirements.txt
   docker save vllm/vllm-openai:<pinned tag> -o vllm.tar      ->   docker load -i vllm.tar
   huggingface-cli download <model> --local-dir model/        ->   serve with HF_HUB_OFFLINE=1
Also: pin every version, keep the checksums the customer's security team signs off, and plan how updates cross over.""")
