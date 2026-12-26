"""Step 1. What audio is to a computer: numbers. Sample rate, size per second, loudness."""
import glob, os
import numpy as np
from voice import AUDIO, load, frame_db, SR

print(f"Sample rate {SR:,} per second, 16-bit (2 bytes) mono:")
print(f"   {SR:,} x 2 bytes = {SR * 2:,} bytes per second = {SR * 2 * 60 / 1e6:.2f} MB per minute")
print(f"   one 20 ms frame = {SR // 50} samples\n")
for p in sorted(glob.glob(os.path.join(AUDIO, "u*.wav"))):
    a = load(p)
    db = frame_db(a)
    print(f"{os.path.basename(p):16} {len(a) / SR:5.2f} s  {len(a):7,} samples  loudest frame {db.max():6.1f} dB  quietest {db.min():6.1f} dB")
print("\nOn your Mac, play one:  afplay data/audio/u1_late.wav")
print("Speech frames sit around -30 to -10 dB; the gaps sit near -50 dB. Step 2 uses that difference.")
