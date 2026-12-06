# Kantha website

The model running entirely in a web page: no server, no GPU, nothing uploaded.

| File | What it is |
|---|---|
| `index.html`, `app.js` | The page. `app.js` is the JavaScript twin of `voicemodel/infer.py` in the model repository. |
| `fx.js` | Cosmetic effects only: scroll reveals and the orb that follows the audio. The page works without it (the Space shell does not load it). |
| `models/*.onnx`, `models/meta.json` | The networks, exported by `python -m voicemodel.export_onnx`. |
| `voices/` | Four sample reference voices with their transcripts. |
| `bench/` | Benchmark scores and clips for the "Listen and compare" section. |
| `vercel.json` | Headers for Vercel: cross-origin isolation (several CPU threads) and caching. |

## How it works

- **Text**: the page loads the model's own Python text code (`src/voicemodel/text/` in
  [Voice-model](https://github.com/saurav-shakya/Voice-model), read from GitHub) under [Pyodide](https://pyodide.org), so normalisation, language tagging and
  tokenising are the same code as in training, not a JavaScript rewrite.
- **Networks**: five ONNX graphs run with [onnxruntime-web](https://onnxruntime.ai)
  (WebAssembly). The Fourier transforms are built into the graphs as convolutions.
- **Sampling loop**: durations, alignment of the reference, Euler steps and
  guidance are plain JavaScript in `app.js`.

## Run it locally

```bash
cd web && python -m http.server 8000
# open http://localhost:8000/
```

The page reads the networks, voices and benchmark files from its own folder and
the text front end from the model repository on GitHub, pinned to the commit
in `MODEL_REVISION` (`app.js`). `?text=<url>` points it
at another copy of `src/voicemodel/text/`, `?site=<url>` at another copy of this folder.

## Deploy

Vercel serves this folder as a static site (project root directory `web`, no
build step): every push to `main` goes live and every pull request gets a
preview. The Hugging Face Space in `../space/` loads the same files from GitHub.

## Rebuild after training

In a checkout of the model repository:

```bash
pip install -e ".[web]"
python -m voicemodel.export_onnx --ckpt checkpoints/cpu_small.pt --out ../Kantha/web/models
```

Then set `MODEL_REVISION` in `app.js` to the model repository commit you exported
from, so the page pairs the graphs with the same text front end.

Then, from this repository, check the page against PyTorch (needs Node with Playwright):

```bash
python tools/check_web.py --ckpt ../Voice-model/checkpoints/cpu_small.pt
```

The check feeds the browser the same starting noise as PyTorch and compares the
two waveforms; they agree to within 0.002 on a scale of -1 to 1.

## Sample voices

`seen_*` clips are held-out recordings of speakers in the training set
(IndicTTS Hindi, IIT Madras). `unseen_hi_male` is from SYSPIN (IISc) and
`unseen_en_speaker` from IndicTTS English; neither speaker was trained on.
IndicTTS is under the IIT Madras licence (redistribution allowed), SYSPIN under CC BY 4.0.

## Hosting

`../space/` holds the two files of the Hugging Face static Space
(`sauravssss/voice-model-demo`): a card and a 45-line page that loads
`index.html` and `app.js` from this repository. The Space therefore follows
whatever is on `main` here, a few minutes after each push. The
`custom_headers` in its card switch on cross-origin isolation, which lets the
networks use several CPU threads.
