"""Gradio demo: multilingual TTS (English / Hindi / Marathi) with Meta MMS-TTS.

Run:  .venv\\Scripts\\python app.py
"""
import html
import sys
import time
from pathlib import Path

import gradio as gr

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))
from tts.inference import mms  # noqa: E402

OUT_DIR = ROOT / "outputs"
LANGS = list(mms.MODELS)  # English, Hindi, Marathi
EXAMPLES = {
    "English": "Hello! This is a small multilingual text to speech demo.",
    "Hindi": "नमस्ते, यह एक छोटा बहुभाषी टेक्स्ट टू स्पीच डेमो है।",
    "Marathi": "नमस्कार, हा एक छोटा बहुभाषिक मजकूर ते भाषण डेमो आहे.",
}
PLACEHOLDERS = {
    "English": "Type English text to speak…",
    "Hindi": "यहाँ हिन्दी में टेक्स्ट लिखें…",
    "Marathi": "येथे मराठीत मजकूर लिहा…",
}
GEN_LABEL = "▶  Generate Speech"

# ---------------------------------------------------------------- status HTML
def status_html(kind: str, message: str, chips: list[str] | None = None) -> str:
    icon = {"ok": "✓", "err": "!", "load": "", "idle": "♪"}[kind]
    chip_html = "".join(f'<span class="chip">{html.escape(c)}</span>' for c in chips or [])
    return (f'<div class="status {kind}"><span class="dot">{icon}</span>'
            f'<span>{html.escape(message)}</span>'
            f'{f"<span class=chips>{chip_html}</span>" if chip_html else ""}</div>')


READY = status_html("idle", f"Ready — select a language and generate speech ({mms.DEVICE.upper()})")


# ---------------------------------------------------------------- handlers
def generate(language, text):
    """Yields (audio_path, download_button, status_html). Backend logic unchanged."""
    hidden = gr.DownloadButton(visible=False)
    no_audio = gr.Audio(value=None, visible=False)
    try:
        text = mms.validate(language, text)
    except ValueError as e:
        yield no_audio, hidden, status_html("err", str(e))
        return
    if not mms.is_loaded(language):
        yield no_audio, hidden, status_html(
            "load", f"Loading {language} model ({mms.MODELS[language]}) on {mms.DEVICE.upper()}… "
                    "first use may download ~145 MB.")
    else:
        yield no_audio, hidden, status_html("load", f"Generating {language} speech…")
    try:
        t0 = time.perf_counter()
        sr, wav = mms.synthesize(language, text)
        path = mms.save_wav(OUT_DIR / f"{language.lower()}_{int(time.time() * 1000)}.wav", sr, wav)
        dt = time.perf_counter() - t0
    except ValueError as e:
        yield no_audio, hidden, status_html("err", str(e))
        return
    except Exception as e:  # network / model errors
        yield no_audio, hidden, status_html("err", f"Generation failed: {type(e).__name__}: {e}")
        return
    yield (
        gr.Audio(value=str(path), visible=True),
        gr.DownloadButton(value=str(path), visible=True),
        status_html("ok", f"{language} audio generated successfully!",
                    [f"Duration {len(wav) / sr:.2f}s", f"Generated in {dt:.2f}s",
                     f"{sr // 1000} kHz", mms.DEVICE.upper()]),
    )


def start_loading():
    return gr.Button(value="Generating…", interactive=False, elem_classes=["loading"])


def stop_loading():
    return gr.Button(value=GEN_LABEL, interactive=True, elem_classes=[])


def switch_language(language, text):
    # Replace text only if it's empty or still one of the sample sentences.
    keep = text and text.strip() and text not in EXAMPLES.values()
    return gr.Textbox(value=text if keep else EXAMPLES[language], placeholder=PLACEHOLDERS[language])


def clear_all():
    return "", gr.Audio(value=None, visible=False), gr.DownloadButton(visible=False), READY


COUNTER_JS = f"""(t) => {{
  const n = (t || '').length, max = {mms.MAX_CHARS};
  return `<div class="counter${{n > max * 0.9 ? ' warn' : ''}}">Characters: ${{n}} / ${{max}}</div>`;
}}"""
FORCE_DARK_JS = "() => { document.body.classList.add('dark'); }"


def counter_html(text: str) -> str:
    return f'<div class="counter">Characters: {len(text)} / {mms.MAX_CHARS}</div>'


# ---------------------------------------------------------------- static HTML
WAVE = """<svg class="wave {side}" viewBox="0 0 600 170" preserveAspectRatio="none">
<defs><linearGradient id="wg{side}" x1="0" x2="1"><stop offset="0" stop-color="#3ad7ff" stop-opacity="0"/>
<stop offset=".45" stop-color="#3ad7ff"/><stop offset="1" stop-color="#9a3dff" stop-opacity=".2"/></linearGradient></defs>
<g fill="none" stroke="url(#wg{side})" stroke-width="1.2">""" + "".join(
    f'<path d="M0 {85 + i * 3} C 120 {20 + i * 9}, 220 {150 - i * 7}, 360 {80 + i * 2} S 520 {30 + i * 8}, 600 {90 - i * 2}" opacity="{0.25 + i * 0.06:.2f}"/>'
    for i in range(10)) + "</g></svg>"

HEADER = f"""
<div class="hero">
  {WAVE.format(side="left")}{WAVE.format(side="right")}
  <div class="mic">
    <svg viewBox="0 0 24 24" fill="none" stroke="#7fe6ff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
      <rect x="9" y="2.5" width="6" height="12" rx="3" fill="rgba(58,215,255,.18)"/>
      <path d="M9 6.5h2M9 9h2M13 6.5h2M13 9h2" stroke-width="1"/>
      <path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21M8.5 21h7"/>
    </svg>
  </div>
  <div class="hero-text">
    <h1>Multilingual <span class="grad">Text-to-Speech</span></h1>
    <p>Convert text into natural speech in English, Hindi and Marathi.</p>
  </div>
  <div class="badge">
    <svg viewBox="0 0 24 24" fill="#ffc531"><path d="M13 2 4 14h7l-1 8 9-12h-7z"/></svg>
    <div><small>Powered by</small>Meta MMS-TTS</div>
  </div>
</div>"""

CARD_TITLE = """<div class="card-title">
<svg viewBox="0 0 24 24" fill="none" stroke="#4aa3ff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/></svg>Enter Text</div>"""

FOOTER = """
<div class="features">
  <div class="f"><svg viewBox="0 0 24 24" fill="none" stroke="#3a9bff" stroke-width="1.8"><circle cx="12" cy="12" r="9.5"/><path d="M2.5 12h19M12 2.5c3 3.2 3 15.8 0 19M12 2.5c-3 3.2-3 15.8 0 19"/></svg>
    <div>English<small>Hindi · Marathi</small></div></div>
  <div class="f"><svg viewBox="0 0 24 24" fill="none" stroke="#ffc531" stroke-width="1.8" stroke-linejoin="round"><path d="M13 2 4 14h7l-1 8 9-12h-7z"/></svg>
    <div>Fast &amp; Lightweight</div></div>
  <div class="f"><svg viewBox="0 0 24 24" fill="none" stroke="#a86bff" stroke-width="1.8"><rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/><rect x="9.5" y="9.5" width="5" height="5" rx="1"/></svg>
    <div>CPU / GPU<small>Support</small></div></div>
  <div class="f"><svg viewBox="0 0 24 24" fill="none" stroke="#ff4d6d" stroke-width="1.8" stroke-linejoin="round"><path d="M12 20.5s-8-4.8-8-10.6A4.4 4.4 0 0 1 12 7a4.4 4.4 0 0 1 8 2.9c0 5.8-8 10.6-8 10.6z"/></svg>
    <div>Powered by<small>Meta MMS-TTS</small></div></div>
</div>"""

# ---------------------------------------------------------------- layout
THEME = gr.themes.Base(primary_hue="indigo", neutral_hue="slate",
                       font=[gr.themes.GoogleFont("Inter"), "Segoe UI", "sans-serif"])

with gr.Blocks(title="Multilingual Text-to-Speech") as demo:
    gr.HTML(HEADER, padding=False)

    language = gr.Radio(LANGS, value="English", show_label=False, container=False, elem_id="lang-tabs")

    with gr.Column(elem_id="main-card"):
        with gr.Row(elem_id="card-head", equal_height=True):
            gr.HTML(CARD_TITLE, padding=False, scale=3)
            counter = gr.HTML(counter_html(EXAMPLES["English"]), padding=False, elem_id="char-count", scale=2)
            clear_text = gr.Button("✕ Clear text", size="sm", elem_id="clear-text", scale=0, min_width=110)

        text = gr.Textbox(value=EXAMPLES["English"], placeholder=PLACEHOLDERS["English"], show_label=False,
                          lines=5, max_lines=12, max_length=mms.MAX_CHARS, elem_id="tts-text")

        with gr.Row(elem_id="action-row"):
            gen_btn = gr.Button(GEN_LABEL, variant="primary", elem_id="gen-btn", scale=3)
            clear_btn = gr.Button("⟲  Clear", elem_id="clear-btn", scale=2)

        with gr.Row(elem_id="result-row"):
            audio = gr.Audio(type="filepath", interactive=False, visible=False, autoplay=True, show_label=False,
                             buttons=["download"], elem_id="tts-audio", scale=5,
                             waveform_options=gr.WaveformOptions(waveform_color="#3a4a8a",
                                                                 waveform_progress_color="#5b8cff"))
            download = gr.DownloadButton("⤓  Download WAV", visible=False, elem_id="download-btn",
                                         scale=1, min_width=170)

        status = gr.HTML(READY, padding=False, elem_id="status")

    gr.HTML(FOOTER, padding=False)

    # events
    language.change(switch_language, [language, text], text, api_name=False)
    text.change(None, text, counter, js=COUNTER_JS, api_name=False)
    clear_text.click(lambda: "", None, text, api_name=False)
    clear_btn.click(clear_all, None, [text, audio, download, status], api_name="clear")
    (gen_btn.click(start_loading, None, gen_btn, api_name=False)
        .then(generate, [language, text], [audio, download, status], api_name="generate",
              show_progress="hidden")
        .then(stop_loading, None, gen_btn, api_name=False))

if __name__ == "__main__":
    demo.queue().launch(theme=THEME, css_paths=[ROOT / "ui" / "style.css"], js=FORCE_DARK_JS,
                        footer_links=[])
