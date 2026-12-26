// The hit map shares the drawing's viewBox and zoom, but never enters its export.
function setupPartLinks(ed, pane, map, info, enablePicking) {
  const mode = document.querySelector("#pickMode");
  const modeLabel = document.querySelector("#pickLabel");
  const show = document.querySelector("#showPart");
  const paint = document.querySelector("#yamlPaint");
  const ns = map.namespaceURI;
  let definitions, references, selected, source, lastPick;
  const touchUI = matchMedia("(pointer: coarse)");
  const tapDelay = 340;
  let pendingTap, finger;
  const labels = {
    cs: ["Kliknutím součást vyberete, dvojklikem ji upravíte.", "Řádek", "V tomto pohledu není zobrazena", "Přejít na definici"],
    en: ["Click a part to select it. Double-click to edit it.", "Line", "Not shown in this view", "Go to definition"]
  };
  const tapHints = {
    cs: "Klepnutím součást vyberete, dvojitým klepnutím ji upravíte.",
    en: "Tap a part to select it. Double-tap to edit it."
  };

  // Only front drawings with selectable meshes have competing click actions.
  // Their enlarged detail is always available for jumping to the source.
  function setMode() {
    const meshes = !modeLabel.hidden && mode.value === "mesh";
    enablePicking(modeLabel.hidden || meshes);
    map.classList.toggle("mesh-mode", meshes);
    if (!modeLabel.hidden) document.querySelector("#meshHint").hidden = !meshes;
    lastPick = null;
    select(selected);
  }
  mode.addEventListener("change", setMode);
  show.onclick = () => {
    pane.focus({preventScroll:true});
    pane.scrollIntoView({block:"center"});
  };

  function clear() {
    source = selected = lastPick = null;
    map.replaceChildren();
    info.hidden = modeLabel.hidden = show.hidden = true;
    enablePicking(true);
    map.classList.remove("mesh-mode");
    paint.style.backgroundImage = "";
  }

  // PyYAML counts Unicode code points. Textarea offsets count UTF-16 code units.
  function ranges(text, data) {
    const offsets = [0];
    for (const ch of text) offsets.push(offsets.at(-1) + ch.length);
    const convert = ([id, a, b]) => ({id, start:offsets[a], end:offsets[b]});
    definitions = new Map(data.definitions.map(convert).map(d => [d.id,d]));
    references = data.references.map(convert).filter(r => definitions.has(r.id));
  }

  function circle(x, y, r) {
    return 'M'+(x-r)+' '+y+'a'+r+' '+r+' 0 1 0 '+(2*r)+' 0a'+r+' '+r+' 0 1 0 '+(-2*r)+' 0Z';
  }

  function shape(r) {
    const {x,y,rx,ry,angle=0,arc,inner} = r;
    const node = document.createElementNS(ns, ry ? "rect" : "path");
    node.setAttribute("transform", "translate("+x+" "+y+") rotate("+angle+")");
    if (ry) {
      for (const [k,v] of Object.entries({x:-rx,y:-ry,width:2*rx,height:2*ry}))
        node.setAttribute(k,v);
    } else if (arc && arc < 180) {
      const t = arc*Math.PI/180, dx = rx*Math.cos(t), dy = rx*Math.sin(t);
      node.setAttribute("d", ["M",0,0,"L",dx,-dy,"A",rx,rx,0,+(arc>90),1,dx,dy,"Z"].join(" "));
    } else {
      node.setAttribute("d", circle(0,0,rx) + (inner ? circle((r.ix??x)-x,(r.iy??y)-y,inner) : ""));
      node.setAttribute("fill-rule","evenodd");
    }
    node.dataset.part = r.id;
    const title = document.createElementNS(ns,"title");
    const action = touchUI.matches ? ["Dvojitým klepnutím upravit", "Double-tap to edit"] :
      ["Dvojklikem upravit", "Double-click to edit"];
    title.textContent = r.id + " · " + action[lang === "cs" ? 0 : 1];
    node.append(title);
    return node;
  }

  function select(id, reveal = false) {
    const def = definitions.get(id);
    selected = def?.id;
    const [hint,line,absent,jump] = labels[lang];
    let first;
    for (const node of map.children) {
      const active = node.dataset.part === selected;
      node.classList.toggle("selected",active);
      if (active && !node.classList.contains("rim")) first ??= node;
    }
    paint.style.backgroundImage = "";
    info.replaceChildren();
    show.hidden = !first;
    info.hidden = !def && map.classList.contains("mesh-mode");
    if (!def) {
      info.textContent = touchUI.matches ? tapHints[lang] : hint;
      return;
    }
    show.textContent = (lang === "cs" ? "Zobrazit ve výkresu" : "Show in drawing") + " · " + id + " ↓";
    const start = source.slice(0,def.start).split("\n").length;
    const count = source.slice(def.start,def.end).trimEnd().split("\n").length;
    const css = getComputedStyle(ed), h = parseFloat(css.lineHeight);
    const y = parseFloat(css.paddingTop)+(start-1)*h;
    paint.style.backgroundImage = 'linear-gradient(transparent '+y+'px, #f8dfa2 '+y+'px '+(y+count*h)+'px, transparent '+(y+count*h)+'px)';
    const link = document.createElement("button");
    link.type = "button";
    link.textContent = id+" · "+line+" "+start;
    link.title = jump;
    link.onclick = () => go(id);
    info.append(link);
    if (!first) info.append(" · "+absent);
    if (first && reveal) pane.dispatchEvent(new CustomEvent("revealpart",{detail:first}));
  }

  function go(id) {
    if (source !== ed.value) return;
    const def = definitions.get(id);
    if (!def) return;
    select(id);
    if (clockForm.locate(id)) return;
    const prefix = source.slice(0,def.start).split("\n");
    const css = getComputedStyle(ed);
    const ctx = document.createElement("canvas").getContext("2d");
    ctx.font = css.fontSize+" "+css.fontFamily;
    ed.focus({preventScroll:true});
    ed.setSelectionRange(def.start,def.end);
    ed.scrollTop = (prefix.length-1.5)*parseFloat(css.lineHeight);
    ed.scrollLeft = ctx.measureText(prefix.at(-1)).width - ed.clientWidth/4;
    ed.scrollIntoView({block:"nearest"});
  }

  function fromSource() {
    if (source !== ed.value || clockForm.active()) return;
    const at = ed.selectionStart;
    const contains = r => r.start <= at && at < r.end;
    const defs = [...definitions.values()];
    const item = references.find(contains) || defs.find(contains) ||
      defs.find(d => d.start > at && d.start-at < 80 && /^ *-? *$/.test(source.slice(at,d.start)));
    if (item?.id !== selected) {
      lastPick = null;
      select(item?.id,true);
    }
  }
  ed.addEventListener("selectionchange",fromSource);
  ed.addEventListener("click",fromSource);
  ed.addEventListener("keyup",fromSource);
  ed.addEventListener("select",fromSource);

  function activate(pick, edit) {
    const box = pane.closest(".diagram-view.expanded");
    const finish = () => {
      if (pick !== lastPick || source !== ed.value) return;
      if (!edit) return go(pick.id);
      select(pick.editId);
      clockForm.editPart(pick.editId);
    };
    if (!box) return finish();
    if (document.fullscreenElement === box) {
      box.addEventListener("fullscreenchange",finish,{once:true});
      document.exitFullscreen();
    } else {
      const dialog = box.closest("dialog");
      dialog.addEventListener("close",finish,{once:true});
      dialog.close();
    }
  }

  // A single tap can scroll the drawing out of view. Wait for the second
  // contact before navigating, even on browsers that send two single clicks.
  function cancelTap() {
    clearTimeout(pendingTap?.timer);
    pendingTap = finger = null;
  }
  document.addEventListener("pointerdown", e => {
    const previous = pendingTap;
    cancelTap();
    if (e.pointerType !== "touch" || !e.isPrimary || !pane.contains(e.target)) return;
    // Click coordinates can snap to nearby SVG shapes on a small screen.
    const x = e.clientX, y = e.clientY;
    const second = previous && previous === lastPick &&
      Math.hypot(previous.clientX-x, previous.clientY-y) <= 10;
    finger = {x, y, second};
  }, true);
  pane.addEventListener("pointercancel", cancelTap);
  pane.addEventListener("click", e => {
    const contact = finger;
    finger = null;
    if (e.defaultPrevented || source !== ed.value || e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) {
      lastPick = null;
      return;
    }
    // Click count reaches two before dblclick. Reuse the initial hit stack,
    // even if selection moved the page or revealed a mesh inset.
    const touch = !!contact || e.pointerType === "touch";
    const mouseDouble = !touch && e.detail === 2 && lastPick &&
      Math.hypot(lastPick.clientX-e.clientX, lastPick.clientY-e.clientY) <= 5;
    // Pointer capture during zoom retargets clicks to the viewport. Inspect
    // the actual stack so coincident wheels can be selected in turn.
    const hits = document.elementsFromPoint(e.clientX,e.clientY).filter(node => node.parentNode === map);
    const ids = [...new Set(hits.map(node => node.dataset.part))];
    const tapDouble = contact?.second && lastPick && ids.includes(lastPick.editId);
    if (mouseDouble || tapDouble) {
      e.preventDefault();
      clearTimeout(lastPick.timer);
      activate(lastPick, true);
      return;
    }
    if (!ids.length) {
      if (!map.classList.contains("mesh-mode")) select(null);
      lastPick = null;
      return;
    }
    // Jumping to YAML can scroll the page. Compare positions in the drawing
    // so the next tap still cycles through coincident wheels after returning.
    const box = map.getBoundingClientRect();
    const x = e.clientX - box.left, y = e.clientY - box.top;
    const tolerance = touch ? 9 : 4;
    const repeat = lastPick && Math.hypot(lastPick.x-x, lastPick.y-y) < tolerance;
    const id = repeat ? ids[(ids.indexOf(selected)+1)%ids.length] : ids[0];
    // Repeated single clicks cycle. A double-click on a stack edits the
    // already highlighted part, or the topmost one if none was selected.
    const editId = ids.includes(selected) ? selected : ids[0];
    const meshHit = map.classList.contains("mesh-mode") && !hits[0].classList.contains("inset");
    const pick = lastPick = {x, y, id, editId,
      clientX:contact?.x ?? e.clientX, clientY:contact?.y ?? e.clientY};
    const expanded = pane.closest(".expanded");
    if (contact) {
      pendingTap = pick;
      pick.timer = setTimeout(() => {
        pendingTap = null;
        if (!meshHit && lastPick === pick && pane.closest(".expanded") === expanded) activate(pick, false);
      }, tapDelay);
    }
    if (meshHit) {
      // Let meshPicking handle the first click. For coaxial gears remember
      // the part belonging to the mesh it actually picked.
      pick.candidates = ids;
      return;
    }
    e.preventDefault();
    if (contact) return;
    if (!touch && expanded) {
      // Leaving fullscreen immediately would put the second click outside the drawing.
      pick.timer = setTimeout(() => {
        if (lastPick === pick && pane.closest(".expanded")) activate(pick, false);
      }, 400);
    } else activate(pick, false);
  });

  // A selected mesh can include an enlarged inset in a separate coordinate
  // system. Reuse its exact geometry without editing the exportable SVG.
  function mesh() {
    if (source !== ed.value) return;
    map.querySelectorAll(".inset").forEach(node => node.remove());
    const svg = pane.querySelector("#stage svg");
    const detail = svg?.querySelector(".astro-mesh");
    if (!detail) return;
    if (lastPick?.candidates) {
      const hit = [...detail.children].find(node => lastPick.candidates.includes(node.dataset.part));
      if (hit) lastPick.editId = hit.dataset.part;
      delete lastPick.candidates;
    }
    const inverse = svg.getCTM().inverse();
    for (const part of detail.querySelectorAll(":scope g [data-part], text")) {
      const id = part.dataset.part || part.textContent;
      if (!definitions.has(id)) continue;
      const bounds = part.getBBox();
      const node = document.createElementNS(ns,part.localName === "circle" ? "circle" : "rect");
      if (node.localName === "circle") {
        for (const name of ["cx","cy","r"]) node.setAttribute(name,part.getAttribute(name));
      } else {
        for (const name of ["x","y","width","height"]) node.setAttribute(name,bounds[name]);
      }
      const m = inverse.multiply(part.getCTM());
      node.setAttribute("transform","matrix("+[m.a,m.b,m.c,m.d,m.e,m.f].join(" ")+")");
      node.dataset.part = id;
      node.classList.add("inset");
      node.classList.toggle("selected",id === selected);
      map.append(node);
    }
  }

  function bind(text, data, regions) {
    clear();
    if (!data?.definitions || text !== ed.value || !regions.length) return;
    ranges(text,data);
    source = text;
    map.setAttribute("viewBox",pane.querySelector("#stage svg").getAttribute("viewBox"));
    const area = r => r.rx * (r.ry || r.rx);
    const rims = [], labels = [];
    for (const r of regions.sort((a,b) => area(b)-area(a))) {
      if (!definitions.has(r.id) || !(r.rx>0)) continue;
      const node = shape(r);
      if (r.label) { labels.push(node); continue; }
      map.append(node);
      // A wheel's pitch circle takes priority over an overlapping disc.
      if (!r.ry && !r.arc && r.inner == null) {
        const rim = node.cloneNode(true);
        rim.classList.add("rim");
        rims.push(rim);
      }
    }
    map.append(...rims,...labels);
    mesh();
    if (!map.childElementCount) return clear();
    modeLabel.hidden = !pane.classList.contains("pickable");
    modeLabel.querySelector("span").textContent = lang === "cs" ? "Vybrat" : "Select";
    mode.options[0].textContent = lang === "cs" ? "Záběr" : "Mesh";
    syncMode();
    setMode();
    fromSource();
  }
  function syncMode() {
    mode.options[1].textContent = clockForm.active() ? (lang === "cs" ? "Součást ve formuláři" : "Form record") :
      (lang === "cs" ? "Definici v YAML" : "YAML definition");
    if (source === ed.value) select(selected);
  }
  function highlight(id) {
    if (source === ed.value) select(id, true);
  }
  return {clear, bind, mesh, highlight, go, syncMode, current:()=>selected};
}
