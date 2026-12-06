# Benchmark

40 sentences (10 each: Hindi, Roman Hinglish, mixed-script Hinglish, Indian
English) and four reference voices, two of them never seen in training.
Language columns are character error rates of Whisper large-v3-turbo listening
to the output (lower is better); similarity is the cosine between ECAPA speaker
embeddings of the output and the reference (higher is better).

<!-- results:start -->
| Model | Size | Hindi | Hinglish (Roman) | Hinglish (mixed) | Indian English | Similarity: trained voices | Similarity: new voices | Speed vs real time, 4 CPU cores |
|---|---|---|---|---|---|---|---|---|
| **Kantha (this project)** | 8.6M | 16% | 22% | 24% | 8% | 0.59 | 0.21 | 7.3x faster |
| F5-Hindi | 151M | 8% | 79% | 47% | 87% | 0.68 | 0.39 | 6.5x slower |
| Chatterbox Multilingual | 0.5B | 4% | 15% | 10% | 2% | 0.78 | 0.73 | 2.9x slower |
| XTTS-v2 | 0.47B | 9% | 31% | 40% | 3% | 0.71 | 0.64 | 1.1x slower |
<!-- results:end -->

The scores and the published clips are in [`web/bench/`](../web/bench), which the
website's "Listen and compare" section reads.

## Run it again

The sentence list, our model's runner, the scorer and the packager are part of
the model package (`voicemodel.eval`, `voicemodel.bench`) in
[saurav-shakya/Voice-model](https://github.com/saurav-shakya/Voice-model).
The baseline runner is here because each baseline needs its own environment.

```bash
pip install -e "../Voice-model[data,eval]"     # a checkout of the model repository

python -m voicemodel.bench.make_jobs --manifest data/processed/manifest.jsonl --out bench
python -m voicemodel.bench.run_ours --ckpt runs/gpu_small/last.pt --bench bench --out bench/out/ours
python benchmarks/run_baseline.py --system f5_hindi --bench bench --out bench/out/f5_hindi   # one venv per baseline
python -m voicemodel.eval.score --bench bench --systems ours f5_hindi

# package scores and clips for the website, then refresh the tables
python -m voicemodel.bench.publish --bench bench --out web/bench \
    --systems ours f5_hindi chatterbox xtts_v2 --audio ours f5_hindi chatterbox
python benchmarks/render_results.py
```

`render_results.py` updates this file and the top-level README, and prints the
table for the model card in the model repository.
