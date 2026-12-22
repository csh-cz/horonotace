import '../mesh-playback.js';

// A standalone player links back to the drawing. In the gallery the parent
// owns navigation, so changing a mesh must not reload the running WebGL scene.
export function meshLink(example, type, en) {
  if (location.protocol === 'file:' || window.embedded) return () => {};
  const incoming = window.frameElement?.readPlayback?.() ?? meshPlayback.take(example);
  let link;
  if (parent === window) {
    link = document.createElement('a');
    link.id = 'frontView';
    link.textContent = en ? 'Front view' : 'Čelní pohled';
    link.style.cssText = 'display:block;color:#ffda90;font:14px/1.5 system-ui,sans-serif;letter-spacing:normal';
    document.querySelector('header h1, header strong').append(link);
  }
  function share(pair) {
    const url = new URL(location.href);
    if (pair) url.searchParams.set('pair', pair);
    else url.searchParams.delete('pair');
    if (url.href !== location.href) {
      try { history.replaceState(history.state, '', url); }
      catch (error) { if (error.name !== 'SecurityError') throw error; }
    }
    if (link) {
      const params = new URLSearchParams({example, lang:en ? 'en' : 'cs', layer:'E'});
      if (pair) params.set('pair', pair);
      link.href = '../../gallery.html?' + params;
    } else {
      parent.postMessage({type, pair}, location.origin);
    }
  }

  // Read synchronously at the last displayed frame, before the gallery
  // unmounts WebGL. Loading time never advances a paused or running train.
  share.connect = (speed, clock, restore) => {
    const read = () => {
      const current = clock();
      if (!current) return;
      const {pair, time, base, fast, playing, stepping} = current;
      const turns = time*fast;
      const end = incoming?.end && incoming.pair === pair && Math.abs(turns-incoming.turns) < 1e-10;
      return {example, pair, turns, end, rate:Number(speed.value)*fast/6, playing,
              origin:base*fast, step:stepping ? fast : undefined};
    };
    if (window.frameElement) window.frameElement.readPlayback = read;
    if (link) meshPlayback.link(link, read);
    const current = clock();
    if (!current || !meshPlayback.matches(incoming, example, current.pair)) return;
    const {turns, rate, playing, origin} = incoming;
    const span = 6*rate;
    const start = Number.isFinite(origin) && origin >= 0 && origin <= turns && turns-origin <= span+1e-9
      ? origin : Math.floor(turns/span)*span;
    const label = rate.toLocaleString(en ? 'en' : 'cs', {maximumSignificantDigits:5})+'×';
    meshPlayback.setSpeed(speed, span/current.fast, label);
    restore(turns/current.fast, start/current.fast, playing);
  };
  return share;
}
