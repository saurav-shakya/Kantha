// Visual effects for the Kantha page: scroll reveals and an orb that follows the
// loudness of whatever audio is playing. Purely cosmetic; the page works without it.
(() => {
  const root = document.documentElement;
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;

  // ------------------------------------------------------------ scroll reveals
  root.classList.add("fx");
  const targets = document.querySelectorAll(".reveal, .meter");
  if ("IntersectionObserver" in window) {
    const seen = new IntersectionObserver((entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) { entry.target.classList.add("in"); seen.unobserve(entry.target); }
      }
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    targets.forEach((node) => seen.observe(node));
  } else {
    targets.forEach((node) => node.classList.add("in"));
  }

  // ------------------------------------------------------------ audio-reactive orb
  if (reduced) return;
  let context = null, analyser = null, data = null, level = 0, running = false;
  const wired = new WeakSet();

  function wire(audio) {
    if (wired.has(audio)) return;
    try {
      context = context || new AudioContext();
      if (!analyser) {
        analyser = context.createAnalyser();
        analyser.fftSize = 512;
        analyser.connect(context.destination);
        data = new Uint8Array(analyser.fftSize);
      }
      context.createMediaElementSource(audio).connect(analyser);
      wired.add(audio);
    } catch (error) {
      console.warn("orb: could not follow this audio", error);
    }
  }

  function tick() {
    let target = 0;
    const playing = [...document.querySelectorAll("audio")].some((a) => !a.paused && !a.ended);
    if (analyser && playing) {
      analyser.getByteTimeDomainData(data);
      let sum = 0;
      for (let i = 0; i < data.length; i++) { const v = (data[i] - 128) / 128; sum += v * v; }
      target = Math.min(1, Math.sqrt(sum / data.length) * 4);
    }
    level += (target - level) * (target > level ? 0.5 : 0.12);
    root.style.setProperty("--level", level.toFixed(3));
    if (playing || level > 0.002) requestAnimationFrame(tick);
    else { running = false; root.style.setProperty("--level", "0"); }
  }

  document.addEventListener("play", (event) => {
    if (!(event.target instanceof HTMLAudioElement)) return;
    wire(event.target);
    if (context && context.state === "suspended") context.resume();
    if (!running) { running = true; requestAnimationFrame(tick); }
  }, true);
})();
