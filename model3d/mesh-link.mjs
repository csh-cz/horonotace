// A standalone player links back to the drawing. In the gallery the parent
// owns navigation, so changing a mesh must not reload the running WebGL scene.
export function meshLink(example, type, en) {
  if (location.protocol === 'file:' || window.embedded) return () => {};
  let link;
  if (parent === window) {
    link = document.createElement('a');
    link.id = 'frontView';
    link.textContent = en ? 'Front view' : 'Čelní pohled';
    link.style.cssText = 'display:block;color:#ffda90;font:14px/1.5 system-ui,sans-serif;letter-spacing:normal';
    document.querySelector('header h1, header strong').append(link);
  }
  return pair => {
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
  };
}
