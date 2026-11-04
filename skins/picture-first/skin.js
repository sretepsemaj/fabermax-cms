/* FaberMax skin: Picture first, motion.
   Scroll scenes: any .g-track (Media pieces, Content sections).
   Home: a .h-stage whose slides come from data-slides (JSON list of {src, alt, category, title}).
   Writes --pic and --words (0..1) on each scene; skin.css turns them into fades. */
(() => {
  const ramp = (p, a, b) => Math.min(1, Math.max(0, (p - a) / (b - a)));
  // Picture in 0.04-0.24, out 0.82-0.95. Words in 0.24-0.40, out 0.66-0.78.
  const curve = (p) => ({
    pic: ramp(p, 0.04, 0.24) * (1 - ramp(p, 0.82, 0.95)),
    words: ramp(p, 0.24, 0.40) * (1 - ramp(p, 0.66, 0.78)),
  });
  const HOME_SECONDS = 8;
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  const set = (el, { pic, words }) => {
    el.style.setProperty("--pic", pic.toFixed(3));
    el.style.setProperty("--words", words.toFixed(3));
  };

  function scrollScenes() {
    const tracks = [...document.querySelectorAll(".g-track")];
    if (!tracks.length) return;
    const update = () => {
      const vh = innerHeight;
      for (const track of tracks) {
        const box = track.getBoundingClientRect();
        if (box.bottom < -vh || box.top > 2 * vh) continue;
        const p = Math.min(1, Math.max(0, -box.top / (box.height - vh)));
        set(track, still.matches ? { pic: 1, words: 1 } : curve(p));
      }
    };
    let queued = false;
    addEventListener("scroll", () => {
      if (queued) return;
      queued = true;
      requestAnimationFrame(() => { queued = false; update(); });
    }, { passive: true });
    addEventListener("resize", update);
    update();
  }

  function homeClock() {
    const stage = document.querySelector(".h-stage");
    if (!stage) return;
    const slides = JSON.parse(stage.dataset.slides || "[]");
    if (!slides.length) return;
    const img = stage.querySelector("img");
    const eyebrow = stage.querySelector(".g-eyebrow");
    const title = stage.querySelector("h2");
    const dots = [...stage.querySelectorAll(".h-dots i")];
    slides.forEach((s) => { const i = new Image(); i.src = s.src; }); // preload
    let shown = -1;
    const tick = () => {
      const t = Date.now() / 1000 / HOME_SECONDS;
      const idx = Math.floor(t) % slides.length;
      if (idx !== shown) { // swap happens while both parts are invisible
        shown = idx;
        const s = slides[idx];
        img.src = s.src; img.alt = s.alt;
        eyebrow.textContent = s.category; title.textContent = s.title;
        dots.forEach((d, i) => d.classList.toggle("on", i === idx));
      }
      set(stage, still.matches ? { pic: 1, words: 1 } : curve(t % 1));
      requestAnimationFrame(tick);
    };
    tick();
  }

  const start = () => { scrollScenes(); homeClock(); };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
