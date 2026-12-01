"""Verify Python version, venv, and project layout."""
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))

ok = True
def check(name, cond):
    global ok
    ok &= bool(cond)
    print(f"[{'OK' if cond else 'FAIL'}] {name}")

check(f"Python 3.12 (found {sys.version.split()[0]})", sys.version_info[:2] == (3, 12))
check(f"Running in .venv ({sys.prefix})", Path(sys.prefix).resolve() == (root / ".venv").resolve())
for d in ["configs", "data/raw", "data/processed", "src/tts", "checkpoints", "outputs"]:
    check(f"dir {d}", (root / d).is_dir())

from tts.text.symbols import SYMBOLS, LANGUAGES
from tts.text.cleaners import clean
check(f"symbols loaded ({len(SYMBOLS)} symbols, langs {list(LANGUAGES)})", len(SYMBOLS) > 0)
check("cleaner en", clean("  Hello   World ", "en") == "hello world")
check("cleaner mr", clean("नमस्कार  जग", "mr") == "नमस्कार जग")
sys.exit(0 if ok else 1)
