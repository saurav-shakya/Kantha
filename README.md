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
| **Kantha 70M (browser model)** | 70M | 8% | 22% | 16% | 9% | 0.69 | 0.20 | 1.3x slower |
| **Kantha 8.6M** | 8.6M | 16% | 22% | 24% | 8% | 0.59 | 0.21 | 7.3x faster |
| F5-Hindi | 151M | 8% | 79% | 47% | 87% | 0.68 | 0.39 | 6.5x slower |
| Chatterbox Multilingual | 0.5B | 4% | 15% | 10% | 2% | 0.78 | 0.73 | 2.9x slower |
| XTTS-v2 | 0.47B | 9% | 31% | 40% | 3% | 0.71 | 0.64 | 1.1x slower |
<!-- results:end -->

Two Kantha checkpoints, same design and same five-speaker data: **70M**
(4 hours on one free Kaggle T4, the one the website runs in the browser, with
8-bit weights) and the earlier **8.6M**. How to read it:

- **Hinglish**, the reason this project exists: Kantha 70M has 16% errors on
  mixed-script Hinglish against 40% for XTTS-v2 and 47% for F5-Hindi, and 22%
  on Roman Hinglish against 31% and 79%. Chatterbox is still clearly better.
- **Hindi**: the 70M model halved the errors of the 8.6M one (16% to 8%) and is
  level with F5-Hindi and XTTS-v2. In **English** the large models are clearer.
- **Trained voices**: similarity rose from 0.59 to 0.69, level with F5-Hindi
  and XTTS-v2.
- **Cloning a new voice** is the big gap, and the larger model did not close it
  (0.20 against 0.39 to 0.73). Five training speakers cannot teach that; more
  speakers is the fix (stage 1).
- **Speed**: the 8.6M model is the only one faster than real time on a CPU
  (7.3x); the 70M model runs about as fast as XTTS-v2.

Forty sentences is a small test and a speech recogniser is not a human
listener. Word error rates, similarity per voice, a sentence-by-sentence
comparison and what changed from 8.6M to 70M are in
[benchmarks/](benchmarks/README.md#detailed-comparison).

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
