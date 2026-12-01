"""Generate one sentence per language and verify the WAV files are valid audio.

Run:  .venv\\Scripts\\python scripts\\smoke_test.py
"""
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from tts.inference import mms  # noqa: E402

SENTENCES = {
    "English": "Hello! This is a small multilingual text to speech demo.",
    "Hindi": "नमस्ते, यह एक छोटा बहुभाषी टेक्स्ट टू स्पीच डेमो है।",
    "Marathi": "नमस्कार, हा एक छोटा बहुभाषिक मजकूर ते भाषण डेमो आहे.",
}

print(f"device={mms.DEVICE}")
ok = True
for lang, text in SENTENCES.items():
    t0 = time.perf_counter()
    sr, wav = mms.synthesize(lang, text)
    dt = time.perf_counter() - t0
    path = mms.save_wav(ROOT / "outputs" / f"test_{lang.lower()}.wav", sr, wav)
    data, sr2 = sf.read(path)
    dur, rms = len(data) / sr2, float(np.sqrt(np.mean(data**2)))
    _, tok = mms.load(lang)
    good = sr2 == sr and dur > 1.0 and rms > 0.01 and np.isfinite(data).all()
    ok &= good
    print(f"[{'PASS' if good else 'FAIL'}] {lang:8s} sr={sr2} dur={dur:.2f}s rms={rms:.3f} "
          f"uroman={getattr(tok, 'is_uroman', False)} time={dt:.2f}s -> {path.name}")

for bad in ["", "   "]:
    try:
        mms.synthesize("English", bad)
        ok = False
        print(f"[FAIL] empty input {bad!r} not rejected")
    except ValueError as e:
        print(f"[PASS] empty input rejected: {e}")

sys.exit(0 if ok else 1)
