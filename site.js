// Keep Back/Forward and shared links in sync without adding a step for every click.
// Only view settings belong in the URL, never the editable model.
function rememberView({lang, styl, layer, example}) {
  const url = new URL(location.href);
  for (const [key, value] of Object.entries({lang, styl, layer, example})) {
    url.searchParams.set(key, value);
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
    rel: "Downloads (DOCX, v0.1)", lic: "© David Knespl / ČSH · EUPL-1.2 (code) + CC-BY-4.0 (documentation)",
    ...english
  };
  const links = [...document.querySelectorAll('a[href^="index.html"], a[href^="gallery.html"], a[href^="editor.html"]')];
  const buttons = document.querySelectorAll("#lang button");
  const spec = document.querySelector("#nSpec");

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
    spec.href = "https://github.com/csh-cz/horonotace/blob/main/spec/" +
      (lang === "en" ? "specification.en.md" : "specifikace.md");
    try { localStorage.setItem("horonotace-lang", lang); } catch (_) {}
    update(lang);
  }

  buttons.forEach(button => { button.onclick = () => apply(button.dataset.l); });
  let lang = new URLSearchParams(location.search).get("lang");
  try { lang = lang || localStorage.getItem("horonotace-lang"); } catch (_) {}
  apply(lang === "en" ? "en" : "cs");
}
