# Multilingual Text-to-Speech — English · हिन्दी · मराठी

A small, fast text-to-speech demo for **English, Hindi and Marathi**, built on Meta's pretrained
**MMS-TTS** models and a modern dark-themed **Gradio** web UI. No training required: it runs
pretrained inference on a regular CPU, or on a GPU when one is available.

> ⚠️ **Model license:** the MMS-TTS models are licensed **CC-BY-NC 4.0 — non-commercial use only**.
> The MIT license in this repo covers only this project's code. See [MODEL_LICENSE.md](MODEL_LICENSE.md).

![App screenshot](docs/screenshots/desktop.png)

## Features

- **Three languages:** English, Hindi and Marathi. Hindi and Marathi take native Devanagari text.
- **Lazy loading:** only the selected language's model is loaded, then cached in memory.
- **CPU / GPU:** uses CUDA automatically if available (e.g. Kaggle T4), otherwise CPU.
- **WAV output** at the model's sample rate (16 kHz).
- **Gradio UI:**
  - language tabs with per-language placeholder text
  - character counter (max 1000) and a *Clear text* control
  - *Generate Speech* button with a loading spinner; it's disabled while generating
  - audio player plus a *Download WAV* button
  - status messages for success and errors, showing audio duration, generation time and device
  - *Clear* button that resets everything
  - responsive layout for desktop and mobile
- **Input checks:** empty text, text over the limit, unsupported language, and text the model
  can't pronounce (e.g. Latin text sent to the Marathi model) each show a clear message.

## Models

| Language | Model ID | Size | Notes |
|---|---|---|---|
| English | [`facebook/mms-tts-eng`](https://huggingface.co/facebook/mms-tts-eng) | ~145 MB | VITS, 36M params |
| Hindi | [`facebook/mms-tts-hin`](https://huggingface.co/facebook/mms-tts-hin) | ~145 MB | Devanagari input |
| Marathi | [`facebook/mms-tts-mar`](https://huggingface.co/facebook/mms-tts-mar) | ~145 MB | Devanagari input |

The weights are **not** stored in this repository. `transformers` downloads them from Hugging Face
the first time each language is used and caches them in `~/.cache/huggingface`. Each MMS model
has a single default voice; there is no voice selection.

## Installation

Requires **Python 3.10+** (tested on 3.12).

```bash
git clone https://github.com/shreeyyaa/TextToSpeech.git
cd TextToSpeech
python -m venv .venv
```

Activate the environment:

```powershell
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
```
```bash
# Linux / macOS
source .venv/bin/activate
```

Install PyTorch for your hardware, then the remaining dependencies:

```bash
# CPU only (smaller download)
pip install torch --index-url https://download.pytorch.org/whl/cpu
# or NVIDIA GPU: pick the CUDA build at https://pytorch.org/get-started/locally/

pip install -r requirements-demo.txt
```

## Run

```bash
python app.py
```

Open **http://127.0.0.1:7860** in your browser. The first time you use each language, it
downloads that model (~145 MB), so the first request is slower.

## CPU / GPU support

The device is picked automatically (`cuda` if `torch.cuda.is_available()`, else `cpu`), and the
status bar shows which one is in use.

- **CPU:** works out of the box. On a laptop CPU, a short sentence takes a few seconds.
- **GPU:** needs well under 1 GB of VRAM. Works on a Kaggle / Colab **T4**. Install a CUDA build
  of PyTorch.

## Tests

```bash
# Generates one sentence per language into outputs/test_*.wav and checks the audio is valid
python scripts/smoke_test.py

# End-to-end UI test in headless Google Chrome (start `python app.py` first).
# Checks tabs, the generating spinner, playback, Download WAV and both Clear controls.
python scripts/ui_test.py http://127.0.0.1:7860/
```

`scripts/ui_test.py` uses only the Python standard library and expects Chrome at the default
Windows location (`CHROME` constant in the script). Change that path on other systems.

## Screenshots

| Desktop | Mobile |
|---|---|
| <img src="docs/screenshots/desktop.png" alt="Desktop view" width="560"> | <img src="docs/screenshots/mobile.png" alt="Mobile view" width="200"> |

To update them, run `python app.py`, generate speech, and replace the files in
`docs/screenshots/`. Running `scripts/ui_test.py` also saves `ui_initial.png`,
`ui_generated.png` and `ui_mobile.png` into the folder given as its second argument.

## Project structure

```
app.py                     Gradio UI (layout + event wiring)
ui/style.css               UI theme (dark glassmorphism, responsive)
src/tts/inference/mms.py   MMS-TTS backend: lazy loading, device choice, synthesis, WAV writing
scripts/smoke_test.py      per-language synthesis test
scripts/ui_test.py         headless-Chrome UI test
scripts/verify_env.py      environment / layout check
requirements-demo.txt      dependencies for the demo
requirements.txt           extra packages reserved for future training experiments (not needed for the demo)
configs/, src/tts/{text,data,models,training}/   placeholder scaffold for future training work
outputs/                   generated WAV files (git-ignored)
```

## License

- **Code:** MIT. See [LICENSE](LICENSE).
- **Models:** Meta MMS-TTS, **CC-BY-NC 4.0 (non-commercial)**. The models aren't included in
  this repo, and they can't be used commercially under this project. See
  [MODEL_LICENSE.md](MODEL_LICENSE.md) for attribution and the citation.

## Acknowledgements

The text-to-speech models come from Meta AI's
[Massively Multilingual Speech (MMS)](https://arxiv.org/abs/2305.13516) project: Pratap et al.,
*Scaling Speech Technology to 1,000+ Languages*, 2023. The UI is built with
[Gradio](https://www.gradio.app/), and inference uses
[🤗 Transformers](https://github.com/huggingface/transformers).
