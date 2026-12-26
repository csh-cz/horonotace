// Both the published image and the live preview contain the original positions
// of the two parts in each mesh. The enlarged insets have a separate coordinate
// system, so only use the shapes directly inside the overlay.
function meshPicking(stage, controls) {
  // Activate the existing buttons, including “All”, so URLs, 3D and exports
  // follow exactly the same path for a diagram click and a keyboard choice.
  const buttons = new Map([...controls.querySelectorAll("button[data-pair]")]
    .map(button => [button.dataset.pair, button]));
  const hint = document.getElementById("meshHint");
  let drawing, bounds, previous, source, contact, enabled = true;
  const motion = meshMotion(stage);
  const pairs = new Map();
  let selected, example, pendingState, pendingSend, parts = [];
  function select(key) {
    selected = key;
    motion.show(drawing, bounds, pairs.get(key), example, pendingState);
    if (drawing) {
      if (pendingSend) motion.follow(pendingState, pendingSend);
      pendingState = pendingSend = undefined;
    }
  }

  function clear() {
    pendingState = pendingSend = undefined;
    pairs.clear();
    motion.clear();
    parts = [];
    previous = source = drawing = contact = null;
    hover(null);
    stage.classList.remove("pickable");
    hint.hidden = true;
  }

  function bind(element, svg, groups) {
    drawing = element;
    bounds = svg.viewBox.baseVal;
    for (const group of groups) {
      const key = group.id.slice(5);
      if (!buttons.has(key)) continue;
      pairs.set(key, group);
      for (const node of group.children) {
        if (!node.hasAttribute("data-part")) continue;
        const num = name => Number(node.getAttribute(name));
        if (node.localName === "circle") {
          parts.push({key, x:num("cx"), y:num("cy"), r:num("r")});
        } else if (node.localName === "rect") {
          const w = num("width") / 2, h = num("height") / 2;
          parts.push({key, x:num("x")+w, y:num("y")+h, w, h});
        }
      }
    }
    stage.classList.toggle("pickable", parts.length > 0);
    hint.hidden = !parts.length;
    hint.textContent = document.documentElement.lang === "en" ?
      "Tap a wheel or pinion. Tap again to cycle through meshes." :
      "Klepněte na kolo nebo pastorek. Opakovaným klepnutím přepnete záběr.";
  }

  async function image(img, file, key, id, state) {
    // Changing only the SVG fragment must not restart loading or the tap cycle.
    if (file && source === file) return select(key);
    clear();
    if (!file || location.protocol === "file:") return;
    selected = key;
    example = id;
    pendingState = state;
    source = file;
    // The part list is replaced on every new drawing, even on a quick A → B → A.
    const pending = parts;
    try {
      const response = await fetch(file);
      if (!response.ok) return;
      const xml = new DOMParser().parseFromString(await response.text(), "image/svg+xml");
      if (pending !== parts || !xml.documentElement.viewBox) return;
      bind(img, xml.documentElement, xml.querySelectorAll(".astro-mesh"));
      select(selected);
    } catch {
      // The mesh buttons and the original SVG link also work without this request.
    }
  }

  function hit(event) {
    if (!enabled || !parts.length || controls.hidden) return;
    // The transformed rectangle includes zoom and pan. Both views centre the
    // drawing with its aspect ratio intact, leaving margins on one axis.
    const box = drawing.getBoundingClientRect();
    const scale = Math.min(box.width / bounds.width, box.height / bounds.height);
    if (!scale) return;
    const x = (event.clientX - box.left - box.width/2) / scale + bounds.x + bounds.width/2;
    const y = (event.clientY - box.top - box.height/2) / scale + bounds.y + bounds.height/2;
    if (x < bounds.x || y < bounds.y || x > bounds.x+bounds.width || y > bounds.y+bounds.height) return;
    const tolerance = event.pointerType === "touch" ? 9 : 4;
    // Mobile browsers can snap consecutive clicks to different SVG elements.
    // Keep the first hit list and its order while tapping the same spot.
    if (previous?.key && buttons.get(previous.key).getAttribute("aria-pressed") === "true" &&
        Math.hypot(previous.x-x,previous.y-y)*scale <= tolerance) {
      const index = previous.keys.indexOf(previous.key) + 1;
      return {...previous, key:previous.keys[index] || ""};
    }
    const hits = [];
    for (const part of parts) {
      const dx = Math.abs(x-part.x), dy = Math.abs(y-part.y);
      const distance = part.r == null ? Math.max(dx-part.w, dy-part.h) : Math.hypot(dx,dy)-part.r;
      const gap = distance * scale;
      if (gap > tolerance) continue;
      // Prefer the pivot or a nearby rim, then smaller discs inside larger ones.
      // Keep every candidate so even exactly coincident gears can be picked.
      const size = part.r ?? part.w;
      const edge = Math.abs(gap);
      const centre = Math.hypot(dx,dy)*scale;
      const score = centre < 1.5 ? -1 : Math.min(edge, centre, tolerance);
      hits.push({key:part.key, score, size});
    }
    if (!hits.length) return;
    hits.sort((a,b) => a.score-b.score || a.size-b.size);
    const keys = [...new Set(hits.map(h => h.key))];
    return {x, y, key:keys[0], keys};
  }

  function hover(picked) {
    stage.classList.toggle("over-gear", !!picked);
    controls.querySelector(".gear-hover")?.classList.remove("gear-hover");
    buttons.get(picked?.key)?.classList.add("gear-hover");
  }
  stage.addEventListener("pointerdown", e => {
    contact = e.isPrimary ? e : null;
    hover(null);
  });
  stage.addEventListener("pointermove", e => {
    if (parts.length && !e.buttons && e.pointerType !== "touch") hover(hit(e));
  });
  stage.addEventListener("pointerleave", () => hover(null));
  stage.addEventListener("click", e => {
    if (e.defaultPrevented || !e.detail || e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    const picked = hit(contact || e);
    contact = null;
    if (!picked) return;
    e.preventDefault();
    previous = picked;
    buttons.get(picked.key).click();
  });
  return {
    image, clear, select,
    enable(value) {
      enabled = value;
      previous = contact = null;
      hover(null);
    },
    snapshot: () => motion.snapshot() || pendingState,
    follow(state, send) {
      if (!meshPlayback.matches(state, example, selected)) return;
      if (drawing) motion.follow(state, send);
      else {
        pendingState = state;
        pendingSend = send;
      }
    },
    detach() {
      pendingSend = undefined;
      motion.detach();
    },
    preview(svg, groups, id, state) {
      clear();
      example = id;
      pendingState = state;
      if (svg && groups.length) bind(svg, svg, groups);
    }
  };
}
