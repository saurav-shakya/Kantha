# Benchmark

40 sentences (10 each: Hindi, Roman Hinglish, mixed-script Hinglish, Indian
English) and four reference voices, two of them never seen in training.
Language columns are character error rates of Whisper large-v3-turbo listening
to the output (lower is better); similarity is the cosine between ECAPA speaker
embeddings of the output and the reference (higher is better).

<!-- results:start -->
| Model | Size | Hindi | Hinglish (Roman) | Hinglish (mixed) | Indian English | Similarity: trained voices | Similarity: new voices | Speed vs real time, 4 CPU cores |
|---|---|---|---|---|---|---|---|---|
| **Kantha 70M** | 70M | 8% | 22% | 16% | 9% | 0.69 | 0.20 | 1.3x slower |
| **Kantha 8.6M (browser model)** | 8.6M | 16% | 22% | 24% | 8% | 0.59 | 0.21 | 7.3x faster |
| F5-Hindi | 151M | 8% | 79% | 47% | 87% | 0.68 | 0.39 | 6.5x slower |
| Chatterbox Multilingual | 0.5B | 4% | 15% | 10% | 2% | 0.78 | 0.73 | 2.9x slower |
| XTTS-v2 | 0.47B | 9% | 31% | 40% | 3% | 0.71 | 0.64 | 1.1x slower |
<!-- results:end -->

Two Kantha checkpoints are listed. Both use the same design and the same
33.7 hours of data from five speakers:

- **Kantha 70M** (`gpu_small`): 39,729 steps, about 4 hours on one free Kaggle T4 GPU.
- **Kantha 8.6M** (`cpu_small`): 33,153 steps on four CPU cores. This is the model the
  website runs in the browser, because its ONNX graphs are about 100 MB, against
  about 350 MB for the 70M one.

Both clone from a style vector of the reference alone (no transcript of the
reference is needed).

## How to read it

- **Hinglish, the reason this project exists.** Kantha 70M has 16% character
  errors on mixed-script Hinglish against 40% for XTTS-v2 and 47% for F5-Hindi.
  On Roman Hinglish it is level with the 8.6M model (22%), ahead of XTTS-v2
  (31%) and far ahead of F5-Hindi (79%). Chatterbox Multilingual, at seven times
  the size, is still the clearest on every language.
- **Hindi.** Going from 8.6M to 70M parameters halved the errors (16% to 8%).
  Kantha 70M is now level with F5-Hindi (8%), a Hindi-only model twice its size,
  and with XTTS-v2 (9%).
- **Indian English** is unchanged (8% to 9%). XTTS-v2 and Chatterbox are clearly
  better (2% to 3%).
- **Trained voices.** Similarity rose from 0.59 to 0.69, level with F5-Hindi
  (0.68) and XTTS-v2 (0.71).
- **New voices are the main gap, and model size did not close it** (0.21 to 0.20,
  against 0.39 to 0.73). Five training speakers cannot teach the model to copy
  a voice it has not heard. The fix is more speakers (stage 1, about 460 hours),
  not more parameters or more steps.
- **Speed.** The 8.6M model is the only one tested that runs faster than real
  time on a CPU (7.3x). The 70M model runs at 1.3x slower than real time, about
  as fast as XTTS-v2 and faster than Chatterbox (2.9x slower) and F5-Hindi
  (6.5x slower). On a GPU all of them are faster than real time.

## Detailed comparison

<!-- details:start -->
**Words heard wrong** (word error rate, lower is better). Stricter than the character rate: one wrong letter makes the whole word wrong.

| Model | Hindi | Hinglish (Roman) | Hinglish (mixed) | Indian English | All 40 sentences (characters) | Licence | Clips published |
|---|---|---|---|---|---|---|---|
| **Kantha 70M** | 23% | 45% | 35% | 10% | 14% | MIT | yes |
| **Kantha 8.6M (browser model)** | 39% | 47% | 54% | 12% | 17% | MIT | yes |
| F5-Hindi | 13% | 99% | 52% | 100% | 55% | CC BY 4.0 | yes |
| Chatterbox Multilingual | 12% | 39% | 20% | 3% | 8% | MIT | yes |
| XTTS-v2 | 15% | 62% | 51% | 4% | 21% | Coqui CPML (non-commercial) | no (licence) |

**Voice similarity per reference voice** (higher is better; 10 sentences each).

| Model | trained: hi female | trained: hi male | new: en speaker | new: hi male |
|---|---|---|---|---|
| **Kantha 70M** | 0.70 | 0.68 | 0.27 | 0.13 |
| **Kantha 8.6M (browser model)** | 0.57 | 0.60 | 0.24 | 0.19 |
| F5-Hindi | 0.70 | 0.67 | 0.39 | 0.40 |
| Chatterbox Multilingual | 0.80 | 0.77 | 0.71 | 0.75 |
| XTTS-v2 | 0.73 | 0.69 | 0.61 | 0.67 |

**Sentence by sentence**: on how many of the 40 sentences Kantha 70M was heard with fewer character errors than each other model (a tie is within one percentage point).

| Kantha 70M against | Fewer errors | Tie | More errors |
|---|---|---|---|
| Kantha 8.6M (browser model) | 19 | 8 | 13 |
| F5-Hindi | 32 | 2 | 6 |
| Chatterbox Multilingual | 6 | 8 | 26 |
| XTTS-v2 | 13 | 7 | 20 |

**What the larger model changed** (8.6M to 70M parameters, same data).

|  | Kantha 8.6M (browser model) | Kantha 70M | Change |
|---|---|---|---|
| Character errors, Hindi | 16% | 8% | -7 points |
| Character errors, Hinglish (Roman) | 22% | 22% | +0 points |
| Character errors, Hinglish (mixed) | 24% | 16% | -8 points |
| Character errors, Indian English | 8% | 9% | +1 points |
| Similarity, trained voices | 0.59 | 0.69 | +0.10 |
| Similarity, new voices | 0.21 | 0.20 | -0.01 |
| Speed vs real time, 4 CPU cores | 7.3x faster | 1.3x slower |  |
<!-- details:end -->

## Limits of this test

- Forty sentences is a small test. A difference of a few points on one
  language is within the noise; the sentence-by-sentence table shows how
  consistent a difference is.
- A speech recogniser is not a human listener. Whisper also corrects small
  slips from context, so error rates measure intelligibility, not naturalness.
- The two trained voices were in Kantha's training data but not in the other
  models', which favours Kantha on the "trained voices" columns. Compare the
  models fairly on the "new voices" columns.
- Speed was measured on the same four CPU cores for every model: all 40
  sentences for Kantha and 4 sentences for each baseline.

The scores and the published clips are in [`web/bench/`](../web/bench), which the
website's "Listen and compare" section reads. XTTS-v2 clips are not published
because of its non-commercial licence; its scores are.

## Run it again

The sentence list, our model's runner, the scorer and the packager are part of
the model package (`voicemodel.eval`, `voicemodel.bench`) in
[saurav-shakya/Voice-model](https://github.com/saurav-shakya/Voice-model).
The baseline runner is here because each baseline needs its own environment.

```bash
pip install -e "../Voice-model[data,eval]"     # a checkout of the model repository

python -m voicemodel.bench.make_jobs --manifest data/processed/manifest.jsonl --out bench
python -m voicemodel.bench.run_ours --ckpt checkpoints/gpu_small.pt --bench bench --out bench/out/ours_70m --no-ref-text
python benchmarks/run_baseline.py --system f5_hindi --bench bench --out bench/out/f5_hindi   # one venv per baseline
python -m voicemodel.eval.score --bench bench --systems ours f5_hindi

# package scores and clips for the website, then refresh the tables
python -m voicemodel.bench.publish --bench bench --out web/bench \
    --systems ours_70m ours f5_hindi chatterbox xtts_v2 --audio ours_70m ours f5_hindi chatterbox --speed bench/speed
python benchmarks/render_results.py
```

`render_results.py` updates this file and the top-level README, and prints the
table for the model card in the model repository.
