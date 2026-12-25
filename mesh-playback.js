// One hand-off per navigation. Measure position in complete turns of the
// faster part, including whole turns (the slower gear still needs them).
// A rate of 1 means one such turn in 8 s, or six per 3D interval of 48 s.
globalThis.meshPlayback = (() => {
  function matches(state, example, pair) {
    return !!state && !!pair && state.example === example && state.pair === pair &&
      typeof state.playing === "boolean" && Number.isFinite(state.turns) &&
      state.turns >= 0 && state.turns < 1e12 &&
      Number.isFinite(state.rate) && state.rate >= 1e-8 && state.rate <= 1e5;
  }

  // New tabs (editor, standalone viewer) cannot rely on an opener. Transfer
  // only motion values in a one-use fragment, never a document or its URL.
  function take(example) {
    if (!location.hash.startsWith("#motion=")) return;
    const hash = location.hash.slice(8);
    history.replaceState(history.state, "", location.pathname + location.search);
    if (hash.length > 1024) return;
    try {
      const state = JSON.parse(decodeURIComponent(hash));
      const query = new URLSearchParams(location.search);
      if (matches(state, example || query.get("example"), query.get("pair"))) return state;
    } catch { /* Invalid fragments have no effect on the drawing. */ }
  }

  function link(anchor, read) {
    function attach(event) {
      if (event.defaultPrevented || !anchor.hasAttribute("href")) return;
      const state = read(), url = new URL(anchor.href);
      const pair = url.searchParams.get("pair");
      const example = url.searchParams.get("example") || url.pathname.split("/").at(-2);
      if (url.origin !== location.origin || !matches(state, example, pair)) return;
      const original = anchor.getAttribute("href");
      url.hash = "motion=" + encodeURIComponent(JSON.stringify(state));
      anchor.href = url.href;
      setTimeout(() => {
        if (anchor.href === url.href) anchor.setAttribute("href", original);
      }, 0);
    }
    anchor.addEventListener("click", attach);
    anchor.addEventListener("auxclick", attach);
  }

  // Prague's five-minute demonstration holds each minute for 70% of its
  // duration, then releases the going train. Keep the unwarped time as well.
  function release(delta) {
    const advance = Math.max(0, (delta % 1 - .70) / .30);
    return Math.floor(delta) + advance*advance*(3-2*advance);
  }

  function setSpeed(select, value, label) {
    select.querySelector("option[data-transfer]")?.remove();
    let option = [...select.options].find(o => Math.abs(Number(o.value) - value) < 1e-10);
    if (!option) {
      option = new Option(label, value);
      option.dataset.transfer = "";
      select.add(option);
    }
    option.selected = true;
  }
  return {matches, take, link, release, setSpeed};
})();
