# Kantha

Zero-shot voice cloning text-to-speech for **Hindi**, **Hinglish** (Roman and
mixed script) and **Indian English**, small enough to run in a web browser.

This repository holds everything around the model: the website and live demo,
the research notes, the benchmark and the plan. The model itself (text front
end, network, training, inference and export) lives in
[saurav-shakya/Voice-model](https://github.com/saurav-shakya/Voice-model).

- **Try it**: the website in `web/` (deployed on Vercel), also mirrored as a
  [Hugging Face Space](https://huggingface.co/spaces/sauravssss/voice-model-demo).
  The model runs on your own device; nothing typed or uploaded leaves it.
- **Weights**: [sauravssss/voice-model](https://huggingface.co/sauravssss/voice-model) on Hugging Face.
- **Data**: [sauravssss/voice-model-starter](https://huggingface.co/datasets/sauravssss/voice-model-starter).

## Benchmark

40 sentences (10 each: Hindi, Roman Hinglish, mixed-script Hinglish, Indian
English) and four reference voices, two of them never seen in training. The
language columns are character error rates of Whisper large-v3-turbo listening
to the output, so lower is better. Similarity is the cosine between ECAPA
speaker embeddings of the output and the reference, so higher is better; for
scale, two real recordings of one speaker average 0.71 and two different
speakers 0.15.

<!-- results:start -->
| Model | Size | Hindi | Hinglish (Roman) | Hinglish (mixed) | Indian English | Similarity: trained voices | Similarity: new voices | Speed vs real time, 4 CPU cores |
|---|---|---|---|---|---|---|---|---|
| **Kantha (this project)** | 8.6M | 16% | 22% | 24% | 8% | 0.59 | 0.21 | 7.3x faster |
| F5-Hindi | 151M | 8% | 79% | 47% | 87% | 0.68 | 0.39 | 6.5x slower |
| Chatterbox Multilingual | 0.5B | 4% | 15% | 10% | 2% | 0.78 | 0.73 | 2.9x slower |
| XTTS-v2 | 0.47B | 9% | 31% | 40% | 3% | 0.71 | 0.64 | 1.1x slower |
<!-- results:end -->

How to read it:

- **Hinglish**, the reason this project exists: fewer errors than XTTS-v2 and
  F5-Hindi, at a fraction of their size. Chatterbox is still clearly better.
- **Plain Hindi and English**: the larger models are clearer (F5-Hindi is a
  Hindi-only model, hence its English column).
- **Speed**: the only one of the four that runs faster than real time on a CPU.
- **Cloning a new voice** is the big gap: 0.21 against 0.39 to 0.73 means it
  does not yet copy the identity of a speaker it has not heard. Five training
  speakers cannot teach that; more speakers is the fix (stage 1).

Our row clones from a style vector of the reference alone. Continuing from the
reference recording with its transcript scored 15%, 26%, 26%, 6% and 0.54 /
0.23, at less than half the speed, so it is not the default. Forty sentences is
a small test and a speech recogniser is not a human listener.

You can listen to every clip side by side in the demo's "Listen and compare" section.

Details, and how to run it again: [benchmarks/](benchmarks/README.md).

## What is here

| Path | What it is |
|---|---|
| `web/` | The website: the model running client-side with ONNX, plus the benchmark listening page ([details](web/README.md)). Deployed on Vercel from this folder. |
| `space/` | The two files of the Hugging Face static Space, a shell that loads `web/` from this repository |
| `benchmarks/` | How the benchmark is run, the open-weight baseline runner and the table renderer |
| `research/` | Competitor and dataset surveys, with sources |
| `docs/` | The plan: stages, data and what each should cost |
| `demos/gradio/` | Gradio demo for a local machine or a paid Space |
| `tools/` | `check_web.py`: checks that the browser output matches PyTorch sample for sample |

## Run the website locally

```bash
cd web && python -m http.server 8000      # then open http://localhost:8000/
```

## Responsible use

Clone only voices you have permission to use. See the end of [docs/PLAN.md](docs/PLAN.md).

## Licence

MIT ([LICENSE](LICENSE)). The sample voices keep the licences of their sources
(IndicTTS, IIT Madras; SYSPIN, CC BY 4.0), and the Vocos vocoder is MIT.
