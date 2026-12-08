(() => {
  const root = document.documentElement;
  const head = document.querySelector('.reader-head');
  if (head) {
    const setHead = () => root.style.setProperty('--reader-head-h', head.offsetHeight + 'px');
    if (window.ResizeObserver) new ResizeObserver(setHead).observe(head);
    setHead();
    window.addEventListener('resize', setHead);
  }
  const down = document.getElementById('font-down');
  const up = document.getElementById('font-up');
  const status = document.getElementById('font-status');
  if (!down || !up) return;
  const KEY = 'ms-reader-font';
  const MIN = 0.8;
  const MAX = 1.8;
  const STEP = 0.1;
  let scale = 1;
  try { scale = parseFloat(localStorage.getItem(KEY)) || 1; } catch (e) {}
  const apply = () => {
    scale = Math.min(MAX, Math.max(MIN, Math.round(scale * 10) / 10));
    root.style.setProperty('--reader-font-scale', String(scale));
    down.disabled = scale <= MIN;
    up.disabled = scale >= MAX;
    if (status) status.textContent = Math.round(scale * 100) + '%';
    try { localStorage.setItem(KEY, String(scale)); } catch (e) {}
  };
  down.addEventListener('click', () => { scale -= STEP; apply(); });
  up.addEventListener('click', () => { scale += STEP; apply(); });
  apply();
})();
