(() => {
  const body = document.body;
  const readerHead = document.querySelector('.reader-head');
  if (readerHead) {
    const setHead = () => document.documentElement.style.setProperty('--reader-head-h', readerHead.offsetHeight + 'px');
    if (window.ResizeObserver) new ResizeObserver(setHead).observe(readerHead);
    setHead();
    window.addEventListener('resize', setHead);
  }
  const root = body.dataset.root || '';
  const lang = body.dataset.lang === 'it' ? 'it' : 'en';
  const params = new URLSearchParams(location.search);
  const file = params.get('file') || '';
  const type = (params.get('type') || '').toLowerCase();
  const title = params.get('title') || '';
  const back = params.get('back') || 'works';
  const otherReader = body.dataset.otherReader || '';

  const L = lang === 'it'
    ? { page: 'Pagina', chapter: 'Capitolo', of: 'di', words: 'parole', loading: 'Caricamento…', error: 'Impossibile aprire questo documento.', fileError: 'Il browser blocca l\'accesso ai file locali. Apri il sito via HTTP, per esempio http://p4.local:8099/ o l\'indirizzo Cloudflare Pages.', backWorks: 'Torna alle opere', backEssays: 'Torna ai saggi', openPdf: 'Se il PDF non compare, aprilo in una nuova scheda.' }
    : { page: 'Page', chapter: 'Chapter', of: 'of', words: 'words', loading: 'Loading…', error: 'This document could not be opened.', fileError: 'The browser blocks local file access. Open the site over HTTP, for example http://p4.local:8099/ or the Cloudflare Pages address.', backWorks: 'Back to the works', backEssays: 'Back to the essays', openPdf: 'If the PDF does not appear, open it in a new tab.' };

  const viewer = document.getElementById('viewer');
  const status = document.getElementById('reader-status');
  const titleEl = document.getElementById('reader-title');
  const backEl = document.getElementById('reader-back');
  const downloadEl = document.getElementById('reader-download');
  const langEl = document.getElementById('reader-lang');
  const info = document.getElementById('page-info');
  const prev = document.getElementById('prev');
  const next = document.getElementById('next');
  const tocOpen = document.getElementById('toc-open');
  const tocDialog = document.getElementById('toc-dialog');
  const tocList = document.getElementById('toc-list');
  const tocClose = document.getElementById('toc-close');
  const fontDown = document.getElementById('font-down');
  const fontUp = document.getElementById('font-up');
  const fontStatus = document.getElementById('font-status');
  const zoomOut = document.getElementById('zoom-out');
  const zoomIn = document.getElementById('zoom-in');
  const zoomFit = document.getElementById('zoom-fit');
  const zoomLevel = document.getElementById('zoom-level');

  const fail = (msg) => {
    status.hidden = false;
    status.textContent = L.error + (msg ? ' ' + msg : '');
  };

  if (!file || !/^documenti\/[^\0]+\.(pdf|epub|txt)$/i.test(file) || file.includes('..') || !['pdf', 'epub', 'txt'].includes(type)) {
    fail('');
    return;
  }

  const url = root + file;
  downloadEl.href = url;
  if (title) { titleEl.textContent = title; document.title = title + ', Mary Shelley\'s World'; }
  backEl.textContent = back === 'essays' ? L.backEssays : L.backWorks;
  backEl.href = back === 'essays' ? body.dataset.essays : body.dataset.works;
  const q = new URLSearchParams({ file, type, title, back, lang: lang === 'en' ? 'it' : 'en' });
  langEl.href = otherReader + '?' + q.toString();
  langEl.setAttribute('hreflang', lang === 'en' ? 'it' : 'en');
  langEl.setAttribute('lang', lang === 'en' ? 'it' : 'en');

  const showNav = (yes) => { prev.hidden = !yes; next.hidden = !yes; if (!yes) info.textContent = ''; };
  const setInfo = (text) => { info.textContent = text || ''; };

  const FONT_KEY = 'ms-reader-font';
  const FONT_MIN = 0.8;
  const FONT_MAX = 1.8;
  const FONT_STEP = 0.1;
  let fontScale = 1;
  try { fontScale = parseFloat(localStorage.getItem(FONT_KEY)) || 1; } catch (e) {}
  const applyFont = () => {
    fontScale = Math.min(FONT_MAX, Math.max(FONT_MIN, Math.round(fontScale * 10) / 10));
    document.documentElement.style.setProperty('--reader-font-scale', String(fontScale));
    if (fontDown) fontDown.disabled = fontScale <= FONT_MIN;
    if (fontUp) fontUp.disabled = fontScale >= FONT_MAX;
    if (fontStatus) fontStatus.textContent = Math.round(fontScale * 100) + '%';
    try { localStorage.setItem(FONT_KEY, String(fontScale)); } catch (e) {}
  };
  const showFont = (yes) => {
    if (fontDown) fontDown.hidden = !yes;
    if (fontUp) fontUp.hidden = !yes;
    if (fontStatus) fontStatus.hidden = !yes;
  };
  if (fontDown) fontDown.addEventListener('click', () => { fontScale -= FONT_STEP; applyFont(); });
  if (fontUp) fontUp.addEventListener('click', () => { fontScale += FONT_STEP; applyFont(); });
  applyFont();
  showFont(false);
  const showZoom = (yes) => {
    if (zoomOut) zoomOut.hidden = !yes;
    if (zoomIn) zoomIn.hidden = !yes;
    if (zoomFit) zoomFit.hidden = !yes;
    if (zoomLevel) zoomLevel.hidden = !yes;
  };
  showZoom(false);

  const loadTxt = async () => {
    showNav(false);
    showFont(true);
    showZoom(false);
    try {
      const res = await fetch(url);
      if (!res.ok) throw new Error(res.status + ' ' + res.statusText);
      const text = await res.text();
      const pre = document.createElement('pre');
      pre.className = 'txt-view';
      pre.textContent = text;
      viewer.appendChild(pre);
      const words = text.trim() ? text.trim().split(/\s+/).length : 0;
      setInfo(words.toLocaleString(lang === 'it' ? 'it-IT' : 'en-GB') + ' ' + L.words);
      status.hidden = true;
    } catch (err) {
      if (location.protocol === 'file:') {
        const frame = document.createElement('iframe');
        frame.className = 'txt-frame';
        frame.src = url;
        frame.title = title || 'TXT';
        viewer.appendChild(frame);
        setInfo('');
        status.hidden = true;
        return;
      }
      throw err;
    }
  };

  const loadPdf = async () => {
    if (!window.pdfjsLib) throw new Error('PDF.js');
    showFont(false);
    showNav(true);
    showZoom(true);
    pdfjsLib.GlobalWorkerOptions.workerSrc = root + 'assets/vendor/pdfjs/pdf.worker.min.js';
    const pdf = await pdfjsLib.getDocument(url).promise;
    const wrap = document.createElement('div');
    wrap.className = 'pdf-viewer';
    const canvas = document.createElement('canvas');
    canvas.className = 'pdf-page';
    wrap.appendChild(canvas);
    viewer.appendChild(wrap);
    let pageNumber = 1;
    let mode = 'fit';
    let zoom = 1.2;
    let currentScale = 1;
    let renderTask = null;

    const render = async () => {
      if (renderTask) { try { renderTask.cancel(); } catch (e) {} renderTask = null; }
      const page = await pdf.getPage(pageNumber);
      const base = page.getViewport({ scale: 1 });
      let scale;
      if (mode === 'fit') {
        const avail = Math.max(280, wrap.clientWidth - 32);
        scale = avail / base.width;
      } else {
        scale = zoom;
      }
      scale = Math.min(4, Math.max(0.4, scale));
      currentScale = scale;
      const viewport = page.getViewport({ scale });
      const dpr = Math.min(2, window.devicePixelRatio || 1);
      canvas.width = Math.floor(viewport.width * dpr);
      canvas.height = Math.floor(viewport.height * dpr);
      canvas.style.width = Math.floor(viewport.width) + 'px';
      canvas.style.height = Math.floor(viewport.height) + 'px';
      const ctx = canvas.getContext('2d');
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      renderTask = page.render({ canvasContext: ctx, viewport });
      await renderTask.promise;
      renderTask = null;
      setInfo(L.page + ' ' + pageNumber + ' ' + L.of + ' ' + pdf.numPages);
      if (zoomLevel) zoomLevel.textContent = Math.round(scale * 100) + '%';
      status.hidden = true;
    };

    const go = async (delta) => {
      const n = pageNumber + delta;
      if (n < 1 || n > pdf.numPages) return;
      pageNumber = n;
      wrap.scrollTop = 0;
      wrap.scrollLeft = 0;
      await render();
    };

    prev.onclick = () => go(-1);
    next.onclick = () => go(1);
    zoomIn.onclick = () => { mode = 'zoom'; zoom = Math.min(4, currentScale * 1.2); render(); };
    zoomOut.onclick = () => { mode = 'zoom'; zoom = Math.max(0.4, currentScale / 1.2); render(); };
    zoomFit.onclick = () => { mode = 'fit'; render(); };
    document.addEventListener('keydown', (ev) => {
      if (ev.key === 'ArrowLeft') go(-1);
      if (ev.key === 'ArrowRight') go(1);
      if (ev.key === '+' || ev.key === '=') { mode = 'zoom'; zoom = Math.min(4, currentScale * 1.2); render(); }
      if (ev.key === '-') { mode = 'zoom'; zoom = Math.max(0.4, currentScale / 1.2); render(); }
    });
    let resizeTimer = null;
    window.addEventListener('resize', () => {
      if (mode !== 'fit') return;
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(render, 150);
    });
    await render();
  };

  const parseXml = (text) => new DOMParser().parseFromString(text, 'application/xml');
  const normalizePath = (base, rel) => {
    let p = rel;
    try { p = decodeURIComponent(rel); } catch (e) {}
    const parts = (base + p).split('/');
    const out = [];
    for (const part of parts) {
      if (part === '' && out.length === 0) continue;
      if (part === '.' || part === '') continue;
      if (part === '..') { out.pop(); continue; }
      out.push(part);
    }
    return out.join('/');
  };
  const tags = (doc, name) => Array.from(doc.getElementsByTagName('*')).filter((n) => n.localName === name);

  const cutBody = (body, fragment) => {
    const clone = body.cloneNode(true);
    if (!fragment) return clone;
    let target = null;
    try { target = clone.querySelector('#' + CSS.escape(fragment)); } catch (e) { target = null; }
    if (!target) return clone;
    let node = target;
    while (node && node.parentNode && node.parentNode !== clone) {
      let sib = node.previousSibling;
      while (sib) { const prev = sib.previousSibling; sib.remove(); sib = prev; }
      node = node.parentNode;
    }
    if (node && node !== clone) {
      let sib = node.previousSibling;
      while (sib) { const prev = sib.previousSibling; sib.remove(); sib = prev; }
    }
    return clone;
  };

  const loadEpub = async () => {
    if (!window.ePub) throw new Error('epub.js not loaded');
    showFont(true);
    showZoom(false);
    showNav(true);

    try {
      const book = ePub(url);
      const rendition = book.renderTo('#viewer', {
        width: '100%',
        height: '100%',
        spread: 'none',
        minSpreadWidth: 800,
        manager: 'default',
        styles: {
          body: 'font-family: inherit; line-height: 1.6;'
        }
      });

      // Load book metadata and navigation
      await book.ready;
      
      // Build TOC from book navigation
      const navigation = book.navigation;
      const tocEntries = [];
      
      if (navigation && navigation.toc) {
        const processToc = (items, depth = 0) => {
          for (const item of items) {
            if (item.href) {
              tocEntries.push({
                label: item.label || (L.chapter + ' ' + (tocEntries.length + 1)),
                href: item.href,
                depth: depth
              });
            }
            if (item.subitems && item.subitems.length) {
              processToc(item.subitems, depth + 1);
            }
          }
        };
        processToc(navigation.toc);
      }

      // Fallback TOC if no navigation
      if (!tocEntries.length) {
        const spine = book.spine;
        if (spine && spine.length) {
          spine.forEach((item, i) => {
            tocEntries.push({
              label: item.label || (L.chapter + ' ' + (i + 1)),
              href: item.href,
              depth: 0
            });
          });
        }
      }

      // Build TOC UI
      tocList.innerHTML = '';
      for (const entry of tocEntries) {
        const li = document.createElement('li');
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.textContent = entry.label;
        btn.style.setProperty('--depth', String(entry.depth || 0));
        btn.addEventListener('click', () => {
          rendition.display(entry.href);
          tocDialog.close();
        });
        li.appendChild(btn);
        tocList.appendChild(li);
      }
      tocOpen.hidden = false;
      tocOpen.onclick = () => tocDialog.showModal();
      tocClose.onclick = () => tocDialog.close();
      tocDialog.addEventListener('click', (ev) => { if (ev.target === tocDialog) tocDialog.close(); });

      // Navigation
      let currentLocation = null;
      
      const go = (delta) => {
        const spine = book.spine;
        if (!spine || !spine.length) return;
        let currentIndex = 0;
        if (currentLocation) {
          currentIndex = spine.findIndex(item => item.href === currentLocation);
        }
        const newIndex = Math.max(0, Math.min(spine.length - 1, currentIndex + delta));
        if (newIndex !== currentIndex) {
          const item = spine[newIndex];
          rendition.display(item.href);
        }
      };

      prev.onclick = () => go(-1);
      next.onclick = () => go(1);

      document.addEventListener('keydown', (ev) => {
        if (ev.key === 'ArrowLeft') go(-1);
        if (ev.key === 'ArrowRight') go(1);
      });

      // Rendition events
      rendition.on('rendered', (section) => {
        currentLocation = section.href;
        
        // Update TOC highlight
        const tocButtons = tocList.querySelectorAll('button');
        tocButtons.forEach(btn => btn.classList.remove('active'));
        const activeBtn = Array.from(tocButtons).find(btn => {
          const entry = tocEntries.find(e => e.label === btn.textContent);
          return entry && entry.href === currentLocation;
        });
        if (activeBtn) activeBtn.classList.add('active');

        // Update page info
        let index = 0;
        const spine = book.spine;
        if (spine && spine.length) {
          index = spine.findIndex(item => item.href === currentLocation);
          if (index < 0) index = 0;
        }
        setInfo(L.chapter + ' ' + (index + 1) + ' ' + L.of + ' ' + (book.spine?.length || 0));
        status.hidden = true;
        window.scrollTo({ top: 0, behavior: 'auto' });
      });

      // Font scaling - apply to rendition iframe
      const applyFont = () => {
        const iframe = document.querySelector('#viewer iframe');
        if (iframe && iframe.contentDocument) {
          iframe.contentDocument.documentElement.style.setProperty('--reader-font-scale', String(fontScale));
        }
      };

      // Keyboard navigation
      document.addEventListener('keydown', (ev) => {
        if (ev.key === 'ArrowLeft') go(-1);
        if (ev.key === 'ArrowRight') go(1);
      });

      prev.onclick = () => go(-1);
      next.onclick = () => go(1);

      // Font controls
      showFont(true);
      showZoom(false);
      showNav(true);

      // Font controls (reuse existing)
      if (fontDown) fontDown.addEventListener('click', () => { fontScale -= FONT_STEP; applyFont(); });
      if (fontUp) fontUp.addEventListener('click', () => { fontScale += FONT_STEP; applyFont(); });
      applyFont();
      showFont(true);
      showZoom(false);
      showNav(true);

      // Initial render - display first spine item
      try {
        const spine = book.spine;
        if (spine && spine.length) {
          await rendition.display(spine[0].href);
        } else {
          await rendition.display();
        }
      } catch (err) {
        console.error('Initial display failed:', err);
        await rendition.display();
      }

      // Handle font scaling on rendition
      const applyFont = () => {
        const iframe = document.querySelector('#viewer iframe');
        if (iframe && iframe.contentDocument) {
          iframe.contentDocument.documentElement.style.setProperty('--reader-font-scale', String(fontScale));
        }
      };

      // Handle font scaling on rendition
      const observer = new MutationObserver(() => {
        const iframe = document.querySelector('#viewer iframe');
        if (iframe && iframe.contentDocument) {
          iframe.contentDocument.documentElement.style.setProperty('--reader-font-scale', String(fontScale));
        }
      });
      observer.observe(document.getElementById('viewer'), { childList: true, subtree: true });

      // Handle errors from rendition
      rendition.on('error', (err) => {
        console.error('Rendition error:', err);
        fail(err && err.message ? err.message : 'EPUB rendering error');
      });

      status.hidden = true;
    } catch (err) {
      console.error('EPUB load failed:', err);
      if (location.protocol === 'file:') fail(L.fileError);
      else fail(err && err.message ? '(' + err.message + ')' : '');
    }
  }

  (async () => {
    try {
      if (type === 'txt') await loadTxt();
      else if (type === 'pdf') await loadPdf();
      else await loadEpub();
    } catch (err) {
      if (location.protocol === 'file:') fail(L.fileError);
      else fail(err && err.message ? '(' + err.message + ')' : '');
    }
  })();
})();
