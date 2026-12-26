// Keep Back/Forward and shared links in sync without adding a step for every click.
// Only view settings belong in the URL, never the editable model.
function rememberView({lang, styl, layer, example, pair, hash = location.hash}) {
  const url = new URL(location.href);
  url.hash = hash;
  if (pair) url.searchParams.set('pair', pair);
  else if (pair === '') url.searchParams.delete('pair');
  for (const [key, value] of Object.entries({lang, styl, layer, example})) {
    if (value !== undefined) url.searchParams.set(key, value);
  }
  if (url.href === location.href) return;
  try {
    history.replaceState(history.state, "", url);
  } catch (error) {
    // Local file previews and browsers that rate-limit history updates can deny this.
    if (error.name !== "SecurityError") throw error;
  }
}

// The static Czech markup is also the fallback when JavaScript is unavailable.
function setupLanguage(english, update) {
  const labels = [...document.querySelectorAll("[data-i18n]")];
  const cs = Object.fromEntries(labels.map(el => [el.dataset.i18n, el.textContent]));
  const en = {
    guide: "First steps", gallery: "Gallery", editor: "Live editor", spec: "Specification",
    rel: "Downloads (DOCX, v0.1)", lic: "© David Knespl / Czech Horological Society · EUPL-1.2 (code) + CC-BY-4.0 (documentation)",
    ...english
  };
  const links = [...document.querySelectorAll('a[href^="index.html"], a[href^="gallery.html"], a[href^="editor.html"]')];
  const buttons = document.querySelectorAll("#lang button");

  function apply(lang) {
    const text = lang === "en" ? en : cs;
    document.documentElement.lang = lang;
    labels.forEach(el => { el.textContent = text[el.dataset.i18n]; });
    buttons.forEach(button => {
      button.classList.toggle("on", button.dataset.l === lang);
      button.setAttribute("aria-pressed", button.dataset.l === lang);
    });
    for (const link of links) {
      const url = new URL(link.href);
      url.searchParams.set("lang", lang);
      link.href = url.href;
    }
    for (const link of document.querySelectorAll('a[href^="spec/"]')) {
      link.setAttribute("href", specPath(lang) + link.hash);
    }
    try { localStorage.setItem("horonotace-lang", lang); } catch (_) {}
    update(lang);
  }

  buttons.forEach(button => { button.onclick = () => apply(button.dataset.l); });
  let lang = new URLSearchParams(location.search).get("lang");
  try { lang = lang || localStorage.getItem("horonotace-lang"); } catch (_) {}
  apply(lang === "en" ? "en" : "cs");
  return apply;
}

// The gallery uses published counts. The editor takes its labels from the rendered YAML.
const pragueMeshes = {
  "correction-1": "157 → 26", "correction-2": "28 → 169",
  "going-1": "112 → 7", "going-2": "72 → 12", "going-3": "60 → 61"
};
const astroMeshes = {sun: "", zodiac: "", moon: ""};

const italianMeshes = {
  "cremona-torrazzo": {
    "r1-2": "7 → 168", "r3-4": "40 → 40", "r4-5": "40 → 37",
    "r6-7": "6 → 177", "r8-9": "6 → 180", "r10-11": "24 → 292",
    "r12-13": "8 → 8", "r14-15": "18 → 24", "r16-17": "1 → 180"
  },
  "clusone-fanzago": {
    "c1-2": "8 → 32", "c3-5": "19 → 57", "c3-4": "19 → 59",
    "c6-7": "20 → 40", "c8-9": "15 → 36", "c10-11": "26 → 67", "c-fg": "40 → 40"
  }
};
const meshNames = {
  "r1-2": ["Vstup", "Input"], "r3-4": ["Mezikolo", "Idler"], "r4-5": ["Předloha", "Countershaft"],
  "r6-7": ["Měsíc", "Moon"], "r8-9": ["30 dní", "30 days"], "r10-11": ["Slunce", "Sun"],
  "r12-13": ["Drak 1", "Dragon 1"], "r14-15": ["Drak 2", "Dragon 2"], "r16-17": ["Šnek", "Worm"],
  "c1-2": ["Vstup", "Input"], "c3-5": ["Slunce", "Sun"], "c3-4": ["Měsíc", "Moon"],
  "c6-7": ["Planeta A", "Planet A"], "c8-9": ["A → B", "A → B"],
  "c10-11": ["Zvěrokruh", "Zodiac"], "c-fg": ["Fáze Měsíce", "Moon phase"]
};
const publishedMeshes = {
  "orloj-astrolab": astroMeshes, "praga-orloj": {...astroMeshes, ...pragueMeshes},
  ...italianMeshes
};

function meshPicker(box, change) {
  const groups = [
    [["Zvýraznit záběr", "Highlight a mesh"], ["", "sun", "zodiac", "moon", ...Object.keys(meshNames)]],
    [["Oprava Měsíce", "Lunar correction"], ["correction-1", "correction-2"]],
    [["Jicí soukolí", "Going train"], ["going-1", "going-2", "going-3"]]
  ];
  const labels = {
    cs: {"": "Všechny", sun: "Slunce", zodiac: "Zvěrokruh", moon: "Měsíc"},
    en: {"": "All", sun: "Sun", zodiac: "Zodiac", moon: "Moon"}
  };
  const buttons = new Map();
  const sections = groups.map(([names, keys]) => {
    const section = document.createElement("div");
    section.setAttribute("role", "group");
    const prompt = document.createElement("span");
    section.append(prompt);
    for (const key of keys) {
      const button = document.createElement("button");
      button.type = "button";
      button.dataset.pair = key;
      button.onclick = () => picker.select(key);
      buttons.set(key, button);
      section.append(button);
    }
    box.append(section);
    return {section, prompt, names, keys};
  });
  const picker = {
    value: new URLSearchParams(location.search).get("pair") || "",
    show(lang, enabled, available = astroMeshes) {
      box.hidden = !enabled;
      const has = key => Object.hasOwn(available, key);
      if (!enabled || !buttons.has(this.value) || !has(this.value)) this.value = "";
      if (enabled) {
        box.classList.toggle("named-meshes", Object.keys(meshNames).some(has));
        for (const {section, prompt, names, keys} of sections) {
          section.hidden = !keys.some(key => !key || has(key));
          prompt.textContent = names[lang === "en" ? 1 : 0];
          section.setAttribute("aria-label", prompt.textContent);
          for (const key of keys) {
            const button = buttons.get(key);
            button.hidden = !!key && !has(key);
            button.setAttribute("aria-pressed", key === this.value);
            if (button.hidden) continue;
            if (meshNames[key]) {
              button.textContent = meshNames[key][lang === "en" ? 1 : 0] + " ";
              button.appendChild(document.createElement("small")).textContent = available[key];
            } else {
              button.textContent = labels[lang][key] || available[key] || "";
            }
          }
        }
        box.setAttribute("aria-label", sections[0].prompt.textContent);
      }
      return this.value;
    },
    select(key) {
      this.value = key;
      change();
    },
    label(key = this.value) {
      const button = buttons.get(key);
      return !key || !Object.hasOwn(pragueMeshes, key) ? button.textContent :
        button.parentElement.getAttribute("aria-label") + " · " + button.textContent;
    }
  };
  return picker;
}

function specPath(lang) {
  return lang === "en" ? "spec/en.html" : "spec/index.html";
}

function modelPath(id, lang) {
  return (lang === "en" ? "examples/en/" : "examples/") + id + ".yaml";
}

const clockExamples = [
  {id:"vezni-jici-bici",      cs:"Věžní stroj (jicí + bicí)",       en:"Tower clock (going + striking)", L:["C","E"]},
  // st marks examples with print, colour print and slide samples.
  {id:"italske-vezni",        cs:"Italský stroj (imaginární)",       en:"Italian clock (imaginary)",      L:["C","E","D"]},
  {id:"praga-orloj",          cs:"Pražský orloj",                    en:"Prague Orloj",                   L:["C","E","D"], model3d:true},
  {id:"praga-orloj-taborsky", cs:"Orloj — Táborský 1570",            en:"Orloj — Táborský 1570",          L:["C","E"]},
  {id:"olomouc-orloj-1811",   cs:"Olomoucký orloj — po opravě 1811", en:"Olomouc Orloj — after the 1811 repair", L:["overview","C","E"]},
  {id:"olomouc-orloj-1866",   cs:"Olomoucký orloj — návrh 1866",     en:"Olomouc Orloj — 1866 design",    L:["C","E"]},
  {id:"cremona-torrazzo",     cs:"Orloj na Torrazzu v Cremoně (1583)", en:"Torrazzo clock, Cremona (1583)", L:["C","E","D"], model3d:true},
  {id:"clusone-fanzago",      cs:"Fanzagův orloj v Clusone (1583)",  en:"Fanzago's clock, Clusone (1583)", L:["C","E","D"], model3d:true},
  {id:"cech-1525",            cs:"Stolní hodiny Jakuba Čecha (1525)", en:"Table clock by Jakub Čech (1525)", L:["C","E","D"], st:true},
  {id:"orloj-astrolab",       cs:"Astroláb (zjednodušený)",          en:"Astrolabe (simplified)",         L:["C","E","D"], model3d:true},
  {id:"ukazka-jednoduchy",    cs:"Jednoduchý závažový stroj",        en:"Simple weight-driven movement",  L:["C","E"], st:true},
  {id:"vezni-pocitadlo",      cs:"Věžní stroj — počitadlo",          en:"Tower clock — count wheel",      L:["C","E"]},
  {id:"ukazka-rozvod", cs:"Rozvod pohybu", en:"Motion transmission", L:["C","E","D"]},
  {id:"ukazka-planetova", cs:"Planetové soukolí", en:"Planetary train", L:["C","E","D"]},
  {id:"ukazka-prehled", cs:"Přehled ústrojí", en:"Assembly overview", L:["C"], overview:true},
  {id:"__sym",                cs:"Katalog symbolů",                  en:"Symbol catalogue",               L:["S"], st:true}
];
