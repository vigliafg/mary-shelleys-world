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
  if (down && up) {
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
  }

  // Reading progress + back-to-top for static text pages.
  const content = document.querySelector('.txt-content');
  if (content) {
    const bar = document.createElement('div');
    bar.className = 'txt-progress';
    bar.setAttribute('aria-hidden', 'true');
    bar.innerHTML = '<span></span>';
    document.body.appendChild(bar);
    const fill = bar.querySelector('span');
    const topButton = document.createElement('button');
    topButton.type = 'button';
    topButton.className = 'btn btn--secondary txt-back-top';
    topButton.textContent = document.documentElement.lang === 'it' ? '↑ Torna in cima' : '↑ Back to top';
    topButton.setAttribute('aria-label', document.documentElement.lang === 'it' ? 'Torna all’inizio del testo' : 'Back to top of the text');
    topButton.hidden = true;
    document.body.appendChild(topButton);
    topButton.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
    const update = () => {
      const rect = content.getBoundingClientRect();
      const total = Math.max(1, content.scrollHeight - window.innerHeight);
      const scrolled = Math.max(0, Math.min(total, -rect.top));
      fill.style.width = Math.round((scrolled / total) * 100) + '%';
      topButton.hidden = window.scrollY < 900;
    };
    window.addEventListener('scroll', update, { passive: true });
    window.addEventListener('resize', update);
    update();
  }
})();
