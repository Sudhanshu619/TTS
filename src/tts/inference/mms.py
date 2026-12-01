"""Minimal multilingual TTS using Meta MMS-TTS (VITS) checkpoints.

Models are loaded lazily on first use per language and cached in memory.
"""
from __future__ import annotations

import threading
import unicodedata
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from transformers import AutoTokenizer, VitsModel

MODELS = {
    "English": "facebook/mms-tts-eng",
    "Hindi": "facebook/mms-tts-hin",
    "Marathi": "facebook/mms-tts-mar",
}
MAX_CHARS = 1000

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
_cache: dict[str, tuple[VitsModel, AutoTokenizer]] = {}
_lock = threading.Lock()


def is_loaded(language: str) -> bool:
    return language in _cache


def load(language: str):
    """Return (model, tokenizer) for `language`, downloading/loading on first call."""
    if language not in MODELS:
        raise ValueError(f"Unsupported language: {language!r}")
    with _lock:
        if language not in _cache:
            repo = MODELS[language]
            tokenizer = AutoTokenizer.from_pretrained(repo)
            model = VitsModel.from_pretrained(repo).to(DEVICE).eval()
            _cache[language] = (model, tokenizer)
    return _cache[language]


def _prepare_text(text: str, tokenizer) -> str:
    text = unicodedata.normalize("NFC", text).strip()
    # Some MMS checkpoints are trained on romanized text and need uroman first.
    if getattr(tokenizer, "is_uroman", False):
        import uroman  # pip install uroman (only needed for such checkpoints)

        text = uroman.Uroman().romanize_string(text)
    return text


def validate(language: str, text: str) -> str:
    if language not in MODELS:
        raise ValueError(f"Please choose one of: {', '.join(MODELS)}.")
    text = (text or "").strip()
    if not text:
        raise ValueError("Please enter some text.")
    if len(text) > MAX_CHARS:
        raise ValueError(f"Text is too long ({len(text)} chars). Limit is {MAX_CHARS}.")
    return text


@torch.inference_mode()
def synthesize(language: str, text: str, seed: int = 0) -> tuple[int, np.ndarray]:
    """Return (sample_rate, float32 waveform)."""
    text = validate(language, text)
    model, tokenizer = load(language)
    inputs = tokenizer(_prepare_text(text, tokenizer), return_tensors="pt")
    if inputs["input_ids"].shape[-1] == 0:
        raise ValueError("Text contains no characters this language model can pronounce.")
    inputs = {k: v.to(DEVICE) for k, v in inputs.items()}
    torch.manual_seed(seed)  # VITS sampling is stochastic; keep output reproducible
    wav = model(**inputs).waveform[0].float().cpu().numpy()
    return model.config.sampling_rate, wav


def save_wav(path: str | Path, sample_rate: int, wav: np.ndarray) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(path, wav, sample_rate, subtype="PCM_16")
    return path
