import '../mesh-playback.js';

// A standalone player links back to the drawing. In the gallery the parent
// owns navigation, so changing a mesh must not reload the running WebGL scene.
export function meshLink(example, type, en) {
  if (location.protocol === 'file:' || window.embedded) return () => {};
  const frame = window.frameElement;
  if (frame?.onMesh) {
    const link = document.createElement('link');
    link.rel = 'stylesheet';
    link.href = '../compact.css';
    document.head.append(link);
  }
  const incoming = !frame && meshPlayback.take(example);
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
    } else if (frame?.onMesh) {
      // Ignore the initial selection until the viewer is ready for commands.
      if (frame.selectMesh) {
        frame.onMesh(pair);
        share.present();
      }
    } else {
      parent.postMessage({type, pair}, location.origin);
    }
  }

  // Connect after the viewer has installed its control handlers.
  // Read synchronously at the last displayed frame, before the gallery
  // unmounts WebGL. Loading time never advances a paused or running train.
  share.connect = (speed, clock, restore, select) => {
    let source = frame?.readPlayback?.() ?? incoming;
    const read = () => {
      const current = clock();
      if (!current) return;
      const {pair, time, base, fast, playing, stepping} = current;
      const turns = time*fast;
      const end = source?.end && source.pair === pair && Math.abs(turns-source.turns) < 1e-10;
      return {example, pair, turns, end, rate:Number(speed.value)*fast/6, playing,
              origin:base*fast, step:stepping ? fast : undefined};
    };
    function apply(state) {
      const current = clock();
      if (!current || !meshPlayback.matches(state, example, current.pair)) return;
      source = state;
      const {turns, rate, playing, origin} = state;
      const span = 6*rate;
      const start = Number.isFinite(origin) && origin >= 0 && origin <= turns && turns-origin <= span+1e-9
        ? origin : Math.floor(turns/span)*span;
      if (Math.abs(Number(speed.value)*current.fast - span) > 1e-10) {
        const label = rate.toLocaleString(en ? 'en' : 'cs', {maximumSignificantDigits:5})+'×';
        meshPlayback.setSpeed(speed, span/current.fast, label);
      }
      restore(turns/current.fast, start/current.fast, playing);
    }
    if (link) meshPlayback.link(link, read);
    if (frame) frame.readPlayback = read;
    apply(source);
    if (frame?.onMesh) {
      frame.selectMesh = select;
      // The WebGL render loop is the only clock in side-by-side mode.
      // Front controls write back only on user input, never on a repaint.
      share.present = () => {
        const state = read();
        if (state) frame.onPlayback(state, apply);
      };
      // Deliver input before the next animation frame. A second command from
      // the drawing must never reuse the pre-reset count of whole turns.
      for (const [selector, event] of [['#play','click'], ['#reset','click'], ['input','input'], ['#speed','change']]) {
        document.querySelector(selector).addEventListener(event, share.present);
      }
      share.present();
    }
  };
  return share;
}
