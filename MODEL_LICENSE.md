# Model license and attribution

This project uses three pretrained text-to-speech models published by **Meta AI** as part of
the **Massively Multilingual Speech (MMS)** project:

| Language | Model ID | Model card |
|---|---|---|
| English | `facebook/mms-tts-eng` | https://huggingface.co/facebook/mms-tts-eng |
| Hindi | `facebook/mms-tts-hin` | https://huggingface.co/facebook/mms-tts-hin |
| Marathi | `facebook/mms-tts-mar` | https://huggingface.co/facebook/mms-tts-mar |

## License: CC-BY-NC 4.0 (non-commercial)

The model cards state: *"The model is licensed as CC-BY-NC 4.0."*
Full license text: https://creativecommons.org/licenses/by-nc/4.0/

What this means for you:

- **Non-commercial use only.** These models may **not** be used for commercial purposes.
  This repository does **not** grant any commercial rights to the models, and nothing in this
  repository should be read as saying the models are commercially usable.
- **Attribution is required.** Credit Meta AI / the MMS authors, link to the license, and
  indicate if changes were made.
- **Generated audio.** Treat speech generated with these models as subject to the same
  non-commercial terms unless you have confirmed otherwise for your use case.
- **Weights are not redistributed here.** This repository contains no model weights; they are
  downloaded by `transformers` from Hugging Face on first use, under Meta's license.

The **MIT License** in [`LICENSE`](LICENSE) covers only this repository's own source code. It does
not change or override the model license.

## Attribution

> Text-to-speech models: Meta AI, Massively Multilingual Speech (MMS) — `facebook/mms-tts-eng`,
> `facebook/mms-tts-hin`, `facebook/mms-tts-mar`, licensed under CC-BY-NC 4.0.
> No changes were made to the model weights.

## Citation

The model cards ask users to cite the MMS paper:

```bibtex
@article{pratap2023mms,
  title   = {Scaling Speech Technology to 1,000+ Languages},
  author  = {Vineel Pratap and Andros Tjandra and Bowen Shi and Paden Tomasello and Arun Babu and
             Sayani Kundu and Ali Elkahky and Zhaoheng Ni and Apoorv Vyas and Maryam Fazel-Zarandi and
             Alexei Baevski and Yossi Adi and Xiaohui Zhang and Wei-Ning Hsu and Alexis Conneau and
             Michael Auli},
  journal = {arXiv},
  year    = {2023},
  note    = {arXiv:2305.13516}
}
```
