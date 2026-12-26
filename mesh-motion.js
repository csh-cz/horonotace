// SVG and canvas angles increase clockwise. These input senses follow the
// local axes of the 3D models. In Clusone use the Sun carrier for the planets
// and the Moon carrier for the phase pair, not absolute dial rotations.
const clockwiseInputs = new Set([
  "going-2", "correction-2", "r3-4", "r6-7", "r10-11", "r12-13", "r14-15",
  "c3-4", "c3-5", "c6-7", "c10-11"
]);

function meshMotion(stage) {
  // A separate transparent layer keeps the published SVG and all exports static.
  const canvas = document.createElement("canvas");
  canvas.className = "mesh-trace";
  canvas.setAttribute("aria-hidden", "true");
  const ctx = canvas.getContext("2d");
  const bar = document.createElement("fieldset");
  bar.hidden = true;
  bar.className = "mesh-motion";
  bar.innerHTML = `
    <button type="button" class="play"></button>
    <button type="button" class="reset">↺</button>
    <input type="range" min="0" max="1" step="0.001" value="0">
    <select><option value=".25">¼×</option><option value=".5">½×</option>
      <option selected value="1">1×</option><option value="4">4×</option></select>
    <span class="motion-ratio"><span></span> → <span></span></span>`;
  stage.before(bar);
  const play = bar.querySelector(".play"), reset = bar.querySelector(".reset");
  const slider = bar.querySelector("input"), speed = bar.querySelector("select");
  const ratio = bar.querySelector(".motion-ratio"), labels = [...ratio.children];
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const tau = 2 * Math.PI;
  let playing = !reduced.matches, frame, last, base, phase, active;
  const text = (cs, en) => document.documentElement.lang === "en" ? en : cs;

  function paint() {
    if (!active) return;
    const {drawing, bounds, marks, rates} = active;
    const box = drawing.getBoundingClientRect(), area = canvas.getBoundingClientRect();
    const scale = Math.min(box.width/bounds.width, box.height/bounds.height);
    if (!scale || !area.width || !area.height) return;
    // Clip to the viewport even at 16× zoom, and match the centred viewBox.
    const dpr = Math.min(devicePixelRatio, 4096/Math.max(area.width, area.height));
    const width = Math.round(area.width*dpr), height = Math.round(area.height*dpr);
    if (canvas.width !== width) canvas.width = width;
    if (canvas.height !== height) canvas.height = height;
    ctx.resetTransform();
    ctx.clearRect(0, 0, width, height);
    ctx.scale(dpr, dpr);
    ctx.translate(box.left-area.left+box.width/2, box.top-area.top+box.height/2);
    ctx.scale(scale, scale);
    ctx.translate(-bounds.x-bounds.width/2, -bounds.y-bounds.height/2);
    const turns = rates.map(rate => rate * position());
    for (const mark of marks) {
      ctx.save();
      ctx.transform(...mark.matrix);
      const turn = turns[mark.index];
      if (mark.lantern && Math.max(...mark.counts) <= 24) drawLantern(mark, turns);
      else if (mark.worm) drawWorm(mark, turn);
      else drawWheel(mark, turn, scale * mark.matrix[0]);
      ctx.restore();
    }
    labels.forEach((label, i) => label.style.setProperty("--angle", turns[i]+"turn"));
  }

  function drawWheel({x, y, radius, color, teeth}, turn, scale) {
    ctx.translate(x, y);
    ctx.rotate(tau*turn - Math.PI/2);
    // Graduations represent tooth pitch, not a reconstruction of the tooth profile.
    // Skip them when individual divisions are too small to resolve.
    const pitch = tau*radius/teeth;
    if (pitch*scale >= 3 && teeth <= 1000) {
      ctx.strokeStyle = color;
      ctx.lineWidth = Math.min(pitch*.32, 1.4);
      ctx.beginPath();
      for (let i=0; i<teeth; i++) {
        const a = i*tau/teeth, c = Math.cos(a), s = Math.sin(a);
        const outer = radius*.96, inner = outer-Math.min(radius*.14, 5);
        ctx.moveTo(c*inner, s*inner);
        ctx.lineTo(c*outer, s*outer);
      }
      ctx.stroke();
    }
    // A single index remains visible on very small pinions. Keep the centre
    // of large wheels clear for the annotations on the astrolabe.
    const size = Math.min(radius*.39, Math.max(3/scale, Math.min(7, radius*.10)));
    ctx.lineCap = "round";
    for (const outline of [true, false]) {
      ctx.strokeStyle = ctx.fillStyle = outline ? "#fffaf0" : color;
      ctx.lineWidth = size * (outline ? 1.2 : .65);
      ctx.beginPath();
      ctx.moveTo(radius*(radius > 80 ? .68 : .17), 0);
      ctx.lineTo(radius, 0);
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(radius, 0, size*(outline ? 1.28 : 1), 0, tau);
      ctx.fill();
    }
  }

  // The R12/R13 detail in schematic_overlay shows a pin wheel head-on
  // and a lantern from the side. Project each trundle onto the vertical
  // axis, fading it on the far half of its orbit.
  function drawLantern({x, y, radius, paper, counts}, turns) {
    ctx.translate(x, y);
    const [n, m] = counts;
    ctx.fillStyle = paper;
    ctx.fillRect(-42, -42, 127, 84);
    ctx.beginPath();
    ctx.arc(0, 0, radius, 0, tau);
    ctx.fillStyle = "#99550b29";
    ctx.fill();
    ctx.strokeStyle = ctx.fillStyle = "#99550b";
    ctx.lineWidth = 2.5;
    ctx.stroke();
    for (let i=0; i<n; i++) {
      const a = tau*(turns[0] + i/n);
      ctx.beginPath();
      ctx.arc(32*Math.cos(a), 32*Math.sin(a), i ? 3 : 4.5, 0, tau);
      ctx.fill();
    }
    ctx.strokeStyle = "#106965";
    for (let i=0; i<m; i++) {
      const a = tau*(turns[1] + (i+.5)/m), h = 32*Math.sin(a);
      ctx.globalAlpha = Math.cos(a) < 0 ? .25 : 1;
      ctx.lineWidth = i ? 3 : 4.5;
      ctx.beginPath();
      ctx.moveTo(36, h);
      ctx.lineTo(79, h);
      ctx.stroke();
    }
    ctx.globalAlpha = 1;
    ctx.lineWidth = 5;
    for (const edge of [36, 79]) {
      ctx.beginPath();
      ctx.moveTo(edge, -39);
      ctx.lineTo(edge, 39);
      ctx.stroke();
    }
  }

  function drawWorm({x, y, width, height, teeth, color}, turn) {
    ctx.beginPath();
    ctx.rect(x, y, width, height);
    ctx.clip();
    ctx.fillStyle = "#fffaf0";
    ctx.fillRect(x, y, width, height);
    ctx.strokeStyle = color;
    ctx.lineWidth = 1.6;
    // The thread advances by one pitch per start and revolution.
    const offset = (turn * teeth % 1) * 4;
    for (let i=-8; i<height+8; i+=4) {
      ctx.beginPath();
      ctx.moveTo(x, y+i+offset);
      ctx.lineTo(x+width, y+i+offset+3);
      ctx.stroke();
    }
  }

  function geometry(group, teeth) {
    // Include the separate Italian detail as well as the two in-situ shapes.
    return [...group.querySelectorAll("[data-part]")].map(node => {
      let matrix = new DOMMatrix();
      for (let parent=node.parentNode; parent!==group; parent=parent.parentNode) {
        const list = parent.transform.baseVal;
        for (let i=list.numberOfItems-1; i>=0; i--) matrix.preMultiplySelf(list.getItem(i).matrix);
      }
      const index = node.dataset.part === group.dataset.driver ? 0 : 1;
      const number = name => Number(node.getAttribute(name));
      const worm = node.localName === "rect";
      // Only a side-on lantern lacks a second circular inset shape.
      const lantern = group.id === "mesh-r12-13" && node.parentNode !== group &&
        node.parentNode.querySelectorAll("[data-part]").length === 1;
      return {matrix:[matrix.a,matrix.b,matrix.c,matrix.d,matrix.e,matrix.f],
        lantern, counts:teeth, paper:group.querySelector("rect").getAttribute("fill"),
        index, teeth:teeth[index], color:index ? "#106965" : "#99550b", worm,
        x:number(worm ? "x" : "cx"), y:number(worm ? "y" : "cy"),
        radius:number("r"), width:number("width"), height:number("height")};
    });
  }

  // A transferred Prague release spans five simulated minutes. Keep the
  // true position in the interval even during the stationary part of a step.
  function position() {
    return base + (active.step ? active.step*meshPlayback.release(phase*5) : phase);
  }
  function snapshot() {
    if (!active) return;
    return {example:active.example, pair:active.group.id.slice(5), playing,
            turns:base + phase*active.span, rate:Number(speed.value),
            step:active.step, origin:active.step ? base : active.origin, end:phase === 1};
  }
  function seek(turns, end) {
    if (Math.abs(turns-Math.round(turns)) < 1e-10) turns = Math.round(turns);
    base = Math.floor(turns);
    phase = turns-base;
    if (end && turns > 0 && phase === 0) { base--; phase = 1; }
    slider.value = phase;
  }

  function restore(state) {
    const {turns, origin, step, rate} = state;
    playing = state.playing;
    if (Math.abs(Number(speed.value)-rate) > 1e-10) {
      const label = rate.toLocaleString(document.documentElement.lang, {maximumSignificantDigits:4})+"×";
      meshPlayback.setSpeed(speed, rate, label);
    }
    active.origin = Number.isFinite(origin) && origin >= 0 && origin <= turns ? origin : undefined;
    if (state.pair.startsWith("going-") && active.origin != null && Number.isFinite(step) && step > 0 &&
        Math.abs(5*step - 6*rate) < 1e-10 && turns-origin <= 5*step+1e-9) {
      active.step = step;
      active.span = 5*step;
      base = origin;
      slider.value = phase = Math.min(1, (turns-base)/active.span);
    } else {
      active.step = undefined;
      active.span = 1;
      seek(turns, state.end);
    }
  }

  function follow(state, send) {
    if (!active || !meshPlayback.matches(state, active.example, active.group.id.slice(5))) return;
    const reschedule = !active.send || playing !== state.playing;
    const step = active.step;
    active.send = send;
    restore(state);
    if (step !== active.step) describeSlider();
    if (reschedule) schedule();
    paint();
  }
  function detach() {
    if (!active?.send) return;
    active.send = undefined;
    schedule();
  }
  function publish() {
    active?.send?.(snapshot());
  }

  function tick(now) {
    if (last != null) phase += (now-last)*Number(speed.value)/(8000*active.span);
    last = now;
    // Keep accumulated turns when the slider wraps. The slower wheel need
    // not have completed a revolution at the end of the current interval.
    base += Math.floor(phase)*active.span;
    phase %= 1;
    slider.value = phase;
    paint();
    frame = requestAnimationFrame(tick);
  }
  function schedule() {
    cancelAnimationFrame(frame);
    last = null;
    const run = !!active && playing;
    play.textContent = run ? text("Pauza", "Pause") : text("Přehrát", "Play");
    if (run && !active.send && !document.hidden) frame = requestAnimationFrame(tick);
  }
  play.onclick = () => { playing = !playing; schedule(); publish(); };
  reset.onclick = () => {
    base = phase = 0;
    active.origin = 0;
    slider.value = 0;
    paint();
    publish();
  };
  speed.onchange = () => {
    if (active.step) {
      seek(position());
      speed.querySelector("option[data-transfer]")?.remove();
      active.step = undefined;
      active.span = 1;
      describeSlider();
    }
    active.origin = undefined;
    schedule();
    publish();
  };
  slider.oninput = () => {
    playing = false;
    schedule();
    phase = Number(slider.value);
    paint();
    publish();
  };
  document.addEventListener("visibilitychange", schedule);
  reduced.addEventListener("change", () => { if (reduced.matches) { playing = false; schedule(); publish(); } });
  new ResizeObserver(paint).observe(stage);
  new MutationObserver(paint).observe(stage, {attributes:true, attributeFilter:["style"]});
  stage.addEventListener("load", paint, true);

  function clear() {
    active = null;
    cancelAnimationFrame(frame);
    canvas.remove();
    bar.hidden = true;
  }
  function describeSlider() {
    slider.title = active?.step ? text("Pět minutových kroků", "Five one-minute steps")
      : text("Jedna otáčka rychlejší části", "One turn of the faster part");
    slider.setAttribute("aria-label", slider.title);
  }
  function show(drawing, bounds, group, example, state) {
    if (!drawing || !stage.classList.contains("pickable")) return clear();
    if (active && active.group === group && active.language === document.documentElement.lang) return;
    clear();
    // Reserve the same row for the full train so consecutive taps on
    // coincident wheels always land at the same coordinates.
    bar.hidden = false;
    bar.disabled = true;
    bar.setAttribute("aria-label", text("Pohyb záběru", "Mesh motion"));
    reset.title = text("Na začátek", "Reset");
    reset.setAttribute("aria-label", reset.title);
    speed.setAttribute("aria-label", text("Rychlost přehrávání", "Playback speed"));
    speed.title = text("Při 1× trvá otáčka rychlejší části 8 sekund.", "At 1× the faster part turns once in 8 seconds.");
    if (speed.selectedOptions[0]?.hasAttribute("data-transfer")) speed.value = "1";
    speed.querySelector("option[data-transfer]")?.remove();
    labels.forEach(label => label.textContent = "–");
    ratio.removeAttribute("title");
    base = phase = 0;
    slider.value = 0;
    const teeth = group?.dataset.teeth?.split(" → ").map(Number);
    if (group?.dataset.driver && teeth?.length === 2 && teeth.every(n => Number.isSafeInteger(n) && n > 0)) {
      const key = group.id.slice(5);
      const sign = clockwiseInputs.has(key) ? 1 : -1;
      // Normalise to one turn of the faster part. Both parts advance by
      // the same number of teeth. R13 turns about the transverse axis.
      const [n, m] = teeth, max = Math.max(n, m);
      const marks = geometry(group, teeth);
      const rates = [sign*m/max, (marks.some(mark => mark.lantern) ? sign : -sign)*n/max];
      active = {drawing, bounds, group, rates, marks, example, span:1, language:document.documentElement.lang};
      if (meshPlayback.matches(state, example, key)) restore(state);
      describeSlider();
      bar.disabled = false;
      labels.forEach((label, i) => {
        label.textContent = teeth[i];
        label.style.fontSize = teeth[i] >= 1000 ? "11px" : "";
      });
      ratio.title = text("Hnací → hnané", "Driver → driven");
      stage.append(canvas);
      paint();
    }
    schedule();
  }
  return {show, clear, snapshot, follow, detach};
}
