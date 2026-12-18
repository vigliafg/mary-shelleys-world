(() => {
  const endpoint = window.MS_METRICS_ENDPOINT || '';
  const events = [];
  window.__msMetrics = events;

  const track = (name, props = {}) => {
    const event = {
      name,
      path: location.pathname + location.search,
      ts: Date.now(),
      ...props,
    };
    events.push(event);
    try {
      window.dispatchEvent(new CustomEvent('ms-metric', { detail: event }));
    } catch (error) {}
    if (endpoint) {
      const body = JSON.stringify(event);
      if (navigator.sendBeacon) {
        navigator.sendBeacon(endpoint, new Blob([body], { type: 'text/plain;charset=UTF-8' }));
      } else {
        fetch(endpoint, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=UTF-8' }, body, keepalive: true }).catch(() => {});
      }
    }
  };

  window.msTrack = track;

  document.addEventListener('click', (event) => {
    const target = event.target.closest ? event.target.closest('[data-track]') : null;
    if (!target) return;
    const props = { ...target.dataset };
    const name = props.track;
    delete props.track;
    track(name, props);
  });

  track('page_view', { title: document.title, lang: document.documentElement.lang || 'en' });
})();
