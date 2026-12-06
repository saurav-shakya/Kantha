---
title: Kantha demo
emoji: 🗣️
colorFrom: red
colorTo: yellow
sdk: static
pinned: false
short_description: Hindi, Hinglish and Indian English voice cloning
custom_headers:
  cross-origin-embedder-policy: require-corp
  cross-origin-opener-policy: same-origin
  cross-origin-resource-policy: cross-origin
---

# Kantha demo

Type Hindi, Hinglish or Indian English, pick a voice, and the model speaks the
text in that voice. The model runs entirely in the browser (ONNX on
WebAssembly); nothing typed or uploaded leaves the device.

- Website, research and benchmark: https://github.com/saurav-shakya/Kantha
- Model code and training recipe: https://github.com/saurav-shakya/Voice-model
- The page (`index.html`, `app.js`) is loaded from `web/` in the Kantha
  repository, with the networks and sample voices; the text front end comes
  from the model repository. Pushing to either updates this demo.
- The current checkpoint is a small research model (8.6 million parameters,
  trained on a CPU). It proves the system end to end; it is not a finished voice.

Only clone a voice you have permission to use.
