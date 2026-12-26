// The viewport owns the transformation. The SVG stays unchanged for export.
function diagramView(stage) {
  const box = document.createElement("div"), bar = document.createElement("div");
  box.className = "diagram-view";
  bar.className = "diagram-tools";
  bar.setAttribute("role", "group");
  stage.before(box);
  box.append(bar, stage);
  stage.tabIndex = 0;
  let scale = 1, x = 0, y = 0, key, language, drag, pinch, moved = false;
  const full = () => document.fullscreenElement === box || box.parentElement === dialog;
  const dialog = document.createElement("dialog");
  dialog.className = "diagram-dialog";
  const labels = {
    cs: ["Prohlížení výkresu", "Oddálit", "Přiblížit", "Přizpůsobit", "Celá obrazovka", "Zavřít",
         "Přiblížení +/− nebo Alt a kolečko myši. Posun tažením nebo šipkami. Klávesa 0 zobrazí celý výkres."],
    en: ["Diagram controls", "Zoom out", "Zoom in", "Fit", "Full screen", "Exit",
         "Zoom with +/− or Alt and the mouse wheel. Drag or use arrow keys to pan. Press 0 to fit."]
  };
  function button(action, symbol, click) {
    const b = document.createElement("button");
    b.type = "button";
    b.dataset.action = action;
    b.textContent = symbol;
    b.onclick = click;
    bar.append(b);
    return b;
  }
  const minus = button("out", "−", () => zoom(scale / 1.5));
  const percent = document.createElement("output");
  bar.append(percent);
  const plus = button("in", "+", () => zoom(scale * 1.5));
  const fit = button("fit", "", reset);
  const expand = button("fullscreen", "", toggleFull);

  function translate() {
    const [group, out, into, resetLabel, start, exit, hint] = labels[language];
    bar.setAttribute("aria-label", group);
    dialog.setAttribute("aria-label", group);
    stage.title = hint;
    if (!stage.href) {
      stage.setAttribute("role", "region");
      stage.setAttribute("aria-label", hint);
    }
    minus.setAttribute("aria-label", minus.title = out);
    plus.setAttribute("aria-label", plus.title = into);
    fit.textContent = resetLabel;
    expand.textContent = full() ? exit : start;
    expand.setAttribute("aria-label", expand.title = expand.textContent);
    expand.setAttribute("aria-pressed", String(full()));
  }
  function paint() {
    const drawing = stage.querySelector("img,svg");
    if (!drawing) return;
    const w = drawing.clientWidth, h = drawing.clientHeight;
    const ratio = drawing.viewBox ? drawing.viewBox.baseVal.width / drawing.viewBox.baseVal.height
                                  : drawing.naturalWidth / drawing.naturalHeight;
    // Ignore the empty margins of a centred, aspect-preserving drawing.
    const limitX = Math.max(0, (Math.min(w,h * (ratio || 1)) * scale - w) / 2);
    const limitY = Math.max(0, (Math.min(h,w / (ratio || 1)) * scale - h) / 2);
    x = Math.max(-limitX, Math.min(limitX, x));
    y = Math.max(-limitY, Math.min(limitY, y));
    stage.style.setProperty("--drawing-transform", "translate("+x+"px,"+y+"px) scale("+scale+")");
    stage.classList.toggle("enlarged", scale > 1);
    percent.value = Math.round(scale * 100) + "%";
    minus.disabled = fit.disabled = scale === 1;
    plus.disabled = scale === 16;
  }
  function reset() {
    drag = pinch = null;
    scale = 1;
    x = y = 0;
    paint();
  }
  function zoom(next, point, previous = point) {
    next = Math.min(16, Math.max(1, next));
    if (point) {
      const r = stage.getBoundingClientRect();
      x = point.x - previous.x + x + (1-next/scale)*(previous.x-r.left-r.width/2-x);
      y = point.y - previous.y + y + (1-next/scale)*(previous.y-r.top-r.height/2-y);
    } else {
      x *= next/scale;
      y *= next/scale;
    }
    scale = next;
    paint();
  }

  // A modal viewport also works on browsers without element fullscreen.
  const marker = document.createComment("diagram");
  function changed() {
    box.classList.toggle("expanded", full());
    translate();
    expand.focus({preventScroll:true});
    paint();
  }
  async function toggleFull() {
    if (dialog.open) return dialog.close();
    if (document.fullscreenElement === box) return document.exitFullscreen();
    if (document.fullscreenEnabled) {
      try { await box.requestFullscreen(); return; }
      catch { /* The embedding page may block fullscreen. */ }
    }
    box.before(marker);
    document.body.append(dialog);
    dialog.append(box);
    dialog.showModal();
    changed();
  }
  dialog.onclose = () => {
    marker.replaceWith(box);
    dialog.remove();
    changed();
  };
  box.addEventListener("fullscreenchange", changed);
  box.addEventListener("keydown", e => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.key === "+" || e.key === "=") zoom(scale * 1.5);
    else if (e.key === "-") zoom(scale / 1.5);
    else if (e.key === "0") reset();
    else if (e.key === "Escape" && full()) toggleFull();
    else if (scale > 1 && ["ArrowRight","ArrowLeft","ArrowUp","ArrowDown"].includes(e.key)) {
      if (e.key === "ArrowRight") x -= 48;
      if (e.key === "ArrowLeft") x += 48;
      if (e.key === "ArrowDown") y -= 48;
      if (e.key === "ArrowUp") y += 48;
      paint();
    } else return;
    e.preventDefault();
  });
  stage.addEventListener("revealpart", e => {
    if (scale === 1) return;
    const r = stage.getBoundingClientRect(), part = e.detail.getBoundingClientRect();
    if (part.left < r.left || part.right > r.right) x += (r.left+r.right-part.left-part.right)/2;
    if (part.top < r.top || part.bottom > r.bottom) y += (r.top+r.bottom-part.top-part.bottom)/2;
    paint();
  });
  stage.addEventListener("wheel", e => {
    if (!e.deltaY || e.ctrlKey || e.metaKey || (!e.altKey && !full() && !box.contains(document.activeElement))) return;
    e.preventDefault();
    zoom(scale * Math.exp(-Math.sign(e.deltaY)*0.18), e);
  }, {passive:false});
  stage.addEventListener("dragstart", e => e.preventDefault());
  stage.addEventListener("pointerdown", e => {
    if (!e.isPrimary || e.button !== 0) return;
    moved = false;
    if (scale === 1) return;
    drag = {id:e.pointerId, left:e.clientX, top:e.clientY, x, y};
    stage.setPointerCapture(e.pointerId);
  });
  stage.addEventListener("pointermove", e => {
    if (drag?.id !== e.pointerId) return;
    const dx = e.clientX-drag.left, dy = e.clientY-drag.top;
    if (!moved && Math.hypot(dx,dy) < 4) return;
    moved = true;
    x = drag.x+dx;
    y = drag.y+dy;
    paint();
  });
  stage.addEventListener("lostpointercapture", () => { drag = null; });
  stage.addEventListener("click", e => {
    if (moved && e.detail) e.preventDefault();
  });
  function gesture(e) {
    if (e.touches.length !== 2) { pinch = null; return; }
    e.preventDefault();
    moved = true;
    drag = null;
    const [a,b] = e.touches;
    const point = {x:(a.clientX+b.clientX)/2, y:(a.clientY+b.clientY)/2};
    const distance = Math.max(1,Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY));
    if (pinch) zoom(scale*distance/pinch.distance, point, pinch.point);
    pinch = {distance, point};
  }
  for (const event of ["touchstart","touchmove","touchend","touchcancel"])
    stage.addEventListener(event, gesture, {passive:false});
  new ResizeObserver(paint).observe(stage);
  stage.addEventListener("load", paint, true);
  return (lang, identity) => {
    language = lang;
    box.hidden = !identity;
    translate();
    if (key !== identity) reset();
    else paint();
    key = identity;
  };
}
