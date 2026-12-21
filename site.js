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

// Shared by the static gallery and the live preview. Only known roles enter a URL.
function meshPicker(box, change) {
  const labels = {
    cs: ["Zvýraznit záběr", "Všechny", "Slunce", "Zvěrokruh", "Měsíc"],
    en: ["Highlight a mesh", "All", "Sun", "Zodiac", "Moon"]
  };
  const roles = ["", "sun", "zodiac", "moon"];
  const prompt = document.createElement("span");
  box.append(prompt);
  const buttons = roles.map(role => {
    const button = document.createElement("button");
    button.type = "button";
    button.dataset.pair = role;
    button.onclick = () => { picker.value = role; change(); };
    box.append(button);
    return button;
  });
  const picker = {
    value: new URLSearchParams(location.search).get("pair") || "",
    show(lang, enabled, available = roles) {
      box.hidden = !enabled;
      if (!enabled || !roles.includes(this.value) || !available.includes(this.value)) this.value = "";
      if (enabled) {
        prompt.textContent = labels[lang][0];
        box.setAttribute("aria-label", prompt.textContent);
        buttons.forEach((button, i) => {
          button.textContent = labels[lang][i+1];
          button.disabled = i !== 0 && !available.includes(roles[i]);
          button.setAttribute("aria-pressed", roles[i] === this.value);
        });
      }
      return this.value;
    },
    label() { return buttons[roles.indexOf(this.value)].textContent; }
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
