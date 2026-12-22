// Resize the existing panes without reloading the iframe or touching playback.
function meshSplitter(views, divider) {
  let preferred, drag, stacked, space, min, max, share, initial, en;

  const clamp = (value, low, high) => Math.max(low, Math.min(high, value));

  function apply(value) {
    share = clamp(value, min, max);
    views.style.setProperty("--front-share", share);
    const front = Math.round(share);
    divider.setAttribute("aria-valuenow", front);
    divider.setAttribute("aria-valuetext", en
      ? "Front view " + front + "%, 3D model " + (100-front) + "%"
      : "Čelní pohled " + front + " %, 3D model " + (100-front) + " %");
  }

  function measure() {
    if (divider.hidden) return;
    const style = getComputedStyle(views);
    stacked = style.flexDirection === "column";
    initial = Number(style.getPropertyValue("--initial-share"));
    space = stacked ? views.clientHeight-divider.offsetHeight : views.clientWidth-divider.offsetWidth;
    if (space <= 0) return;
    // Keep controls reachable on both sides. A temporary constraint on a
    // small screen must not overwrite the user's preferred split.
    const percent = pixels => Math.ceil(100*pixels/space);
    min = clamp(percent(stacked ? 215 : 300), 25, 42);
    max = 100 - clamp(percent(stacked ? 280 : 300), 25, stacked ? 48 : 42);
    divider.setAttribute("aria-orientation", stacked ? "horizontal" : "vertical");
    divider.setAttribute("aria-valuemin", min);
    divider.setAttribute("aria-valuemax", max);
    apply(preferred ?? initial);
  }

  function move(value) {
    apply(value);
    preferred = share;
  }
  function reset() {
    preferred = undefined;
    apply(initial);
  }
  const position = event => stacked ? event.clientY : event.clientX;
  divider.addEventListener("pointerdown", event => {
    if (!event.isPrimary || event.button !== 0 || drag) return;
    measure();
    drag = {id:event.pointerId, start:position(event), share, stacked};
    divider.setPointerCapture(event.pointerId);
    divider.classList.add("dragging");
    divider.focus({preventScroll:true});
  });
  divider.addEventListener("pointermove", event => {
    if (drag?.id !== event.pointerId || stacked !== drag.stacked) return;
    move(drag.share + 100*(position(event)-drag.start)/space);
  });
  divider.addEventListener("lostpointercapture", event => {
    if (drag?.id !== event.pointerId) return;
    drag = null;
    divider.classList.remove("dragging");
  });
  divider.addEventListener("dblclick", reset);
  divider.addEventListener("keydown", event => {
    if (event.altKey || event.ctrlKey || event.metaKey) return;
    if (event.key === (stacked ? "ArrowUp" : "ArrowLeft")) move(share-5);
    else if (event.key === (stacked ? "ArrowDown" : "ArrowRight")) move(share+5);
    else if (event.key === "Home") move(min);
    else if (event.key === "End") move(max);
    else if (event.key === "Enter") reset();
    else return;
    event.preventDefault();
  });

  new ResizeObserver(measure).observe(views);
  return (lang, both) => {
    divider.hidden = !both;
    if (!both) return;
    en = lang === "en";
    divider.setAttribute("aria-label", en ? "Resize front view" : "Změnit velikost čelního pohledu");
    divider.title = en
      ? "Drag or use arrow keys to resize. Double-click or press Enter to reset."
      : "Velikost změníte tažením nebo šipkami. Výchozí poměr obnovíte dvojklikem nebo klávesou Enter.";
    measure();
  };
}
