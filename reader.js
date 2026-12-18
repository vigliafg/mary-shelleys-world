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
  const work = params.get('work') || '';
  const edition = params.get('edition') || '';
  const bibliography = body.dataset.bibliography || '';
  const otherReader = body.dataset.otherReader || '';

  const L = lang === 'it'
    ? { page: 'Pagina', chapter: 'Capitolo', of: 'di', words: 'parole', loading: 'Caricamento…', error: 'Impossibile aprire questo documento. Scarica il file o torna indietro.', fileError: 'Il browser blocca l\'accesso ai file locali. Apri il sito via HTTP, dalla versione online o da un server locale.', backWorks: 'Torna alle opere', backEssays: 'Torna ai saggi', backBibliography: 'Torna alla bibliografia', openPdf: 'Se il PDF non compare, aprilo in una nuova scheda.', workPage: 'Scheda opera', switchEdition: 'Cambia edizione', cite: 'Come citare questo testo', copy: 'Copia', copied: 'Copiato', copyError: 'Copia non riuscita: seleziona il testo e copialo manualmente.', searchPdf: 'Cerca nella pagina', noMatches: 'nessuna occorrenza', matches: 'occorrenze', italian: 'it' }
    : { page: 'Page', chapter: 'Chapter', of: 'of', words: 'words', loading: 'Loading…', error: 'This document could not be opened. Try downloading the file or go back.', fileError: 'The browser blocks local file access. Open the site over HTTP, from the live site or a local server.', backWorks: 'Back to the works', backEssays: 'Back to the essays', backBibliography: 'Back to the bibliography', openPdf: 'If the PDF does not appear, open it in a new tab.', workPage: 'Work page', switchEdition: 'Switch edition', cite: 'How to cite this text', copy: 'Copy', copied: 'Copied', copyError: 'Copy failed — select the text and copy it manually.', searchPdf: 'Search in page', noMatches: 'no matches', matches: 'matches', italian: 'it' };

  const escHtml = (value) => String(value).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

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
  const contextEl = document.getElementById('reader-context');

  const fail = (msg) => {
    status.hidden = false;
    status.textContent = msg || L.error;
  };

  const renderContext = () => {
    if (!contextEl) return;
    if (back !== 'works' || !work || !/^[a-z0-9-]+$/.test(work)) {
      contextEl.hidden = true;
      return;
    }
    const worksHref = body.dataset.works || 'works.html';
    const workHref = lang === 'it' ? `opere/${work}/index.html` : `works/${work}/index.html`;
    const pgMatch = file.match(/PG(\d+)/i);
    const pg = pgMatch ? pgMatch[1] : '';
    const editionText = edition ? ` <span aria-hidden="true">/</span> <span>${escHtml(edition)}</span>` : '';
    const cite = lang === 'it'
      ? `Mary Shelley, ${title}${edition ? ', ' + edition : ''}.${pg ? ' Progetto Gutenberg, eBook ' + pg + '.' : ''}`
      : `Mary Shelley, ${title}${edition ? ', ' + edition : ''}.${pg ? ' Project Gutenberg eBook ' + pg + '.' : ''}`;
    let editionSwitch = '';
    if (work === 'frankenstein') {
      const pair = file.includes('PG41445') ? ['PG41445', 'PG42324'] : file.includes('PG42324') ? ['PG42324', 'PG41445'] : null;
      if (pair) {
        const otherFile = file.replace(pair[0], pair[1]);
        const otherEdition = lang === 'it'
          ? (pair[1] === 'PG42324' ? 'Edizione 1831' : 'Edizione 1818')
          : (pair[1] === 'PG42324' ? '1831 edition' : '1818 edition');
        const switchParams = new URLSearchParams({ file: otherFile, type: 'epub', title, back, lang, work, edition: otherEdition });
        editionSwitch = `<a href="?${switchParams.toString()}">${L.switchEdition}: ${escHtml(otherEdition)}</a>`;
      }
    }
    contextEl.innerHTML = `
      <div class="reader-context__crumbs"><a href="${escHtml(worksHref)}">${lang === 'it' ? 'Opere' : 'Works'}</a> <span aria-hidden="true">/</span> <a href="${escHtml(workHref)}">${escHtml(title)}</a>${editionText}</div>
      <div class="reader-context__actions">
        <a href="${escHtml(workHref)}">${L.workPage}</a>
        ${editionSwitch}
      </div>
      <details class="reader-cite">
        <summary>${L.cite}</summary>
        <div class="reader-cite__box">
          <span id="reader-cite-text">${escHtml(cite)}</span>
          <button type="button" class="btn btn--secondary" id="reader-cite-copy">${L.copy}</button>
          <span id="reader-cite-status" class="visually-hidden" role="status" aria-live="polite"></span>
        </div>
      </details>`;
    contextEl.hidden = false;
    const copyBtn = document.getElementById('reader-cite-copy');
    if (copyBtn) {
      copyBtn.addEventListener('click', async () => {
        try {
          if (navigator.clipboard && window.isSecureContext) {
            await navigator.clipboard.writeText(cite);
          } else {
            const area = document.createElement('textarea');
            area.value = cite;
            area.style.position = 'fixed';
            area.style.opacity = '0';
            document.body.appendChild(area);
            area.select();
            document.execCommand('copy');
            area.remove();
          }
          const original = copyBtn.textContent;
          copyBtn.textContent = L.copied;
          const statusEl = document.getElementById('reader-cite-status');
          if (statusEl) statusEl.textContent = L.copied;
          if (window.msTrack) window.msTrack('reader_cite', { work, edition });
          setTimeout(() => { copyBtn.textContent = original; }, 1800);
        } catch (error) {
          const statusEl = document.getElementById('reader-cite-status');
          if (statusEl) statusEl.textContent = L.copyError;
        }
      });
    }
  };

  renderContext();

  if (!file || !/^documenti\/[^\0]+\.(pdf|epub|txt)$/i.test(file) || file.includes('..') || !['pdf', 'epub', 'txt'].includes(type)) {
    fail('');
    return;
  }

  const url = root + file;
  downloadEl.href = url;
  if (title) { titleEl.textContent = title; document.title = title + ', Mary Shelley\'s World'; }
  backEl.textContent = back === 'essays' ? L.backEssays : back === 'bibliography' ? L.backBibliography : L.backWorks;
  backEl.href = back === 'essays' ? body.dataset.essays : back === 'bibliography' ? bibliography : body.dataset.works;
  const q = new URLSearchParams({ file, type, title, back, lang: lang === 'en' ? 'it' : 'en' });
  if (work) q.set('work', work);
  if (edition) q.set('edition', edition);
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
  let fontHook = null;
  const applyFont = () => {
    fontScale = Math.min(FONT_MAX, Math.max(FONT_MIN, Math.round(fontScale * 10) / 10));
    document.documentElement.style.setProperty('--reader-font-scale', String(fontScale));
    if (fontDown) fontDown.disabled = fontScale <= FONT_MIN;
    if (fontUp) fontUp.disabled = fontScale >= FONT_MAX;
    if (fontStatus) fontStatus.textContent = Math.round(fontScale * 100) + '%';
    try { localStorage.setItem(FONT_KEY, String(fontScale)); } catch (e) {}
    if (fontHook) fontHook(fontScale);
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
    wrap.setAttribute('role', 'document');
    const pageWrap = document.createElement('div');
    pageWrap.className = 'pdf-page-wrap';
    const canvas = document.createElement('canvas');
    canvas.className = 'pdf-page';
    canvas.setAttribute('aria-hidden', 'true');
    const textLayer = document.createElement('div');
    textLayer.className = 'pdf-text-layer';
    pageWrap.appendChild(canvas);
    pageWrap.appendChild(textLayer);
    wrap.appendChild(pageWrap);
    viewer.appendChild(wrap);

    // Search control for the current page text layer.
    const searchBox = document.createElement('span');
    searchBox.className = 'pdf-page-search';
    const searchInput = document.createElement('input');
    searchInput.type = 'search';
    searchInput.placeholder = L.searchPdf;
    searchInput.setAttribute('aria-label', L.searchPdf);
    const searchStatus = document.createElement('span');
    searchStatus.className = 'reader-info';
    searchStatus.setAttribute('role', 'status');
    searchStatus.setAttribute('aria-live', 'polite');
    searchBox.append(searchInput, searchStatus);
    const toolbar = document.querySelector('.reader-toolbar');
    if (toolbar) toolbar.appendChild(searchBox);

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
      try {
        const textContent = await page.getTextContent();
        textLayer.innerHTML = '';
        textLayer.style.width = Math.floor(viewport.width) + 'px';
        textLayer.style.height = Math.floor(viewport.height) + 'px';
        textLayer.style.setProperty('--scale-factor', String(scale));
        if (pdfjsLib.renderTextLayer) {
          const textTask = pdfjsLib.renderTextLayer({ textContentSource: textContent, container: textLayer, viewport, textDivs: [] });
          await textTask.promise;
        }
        applyPdfSearch();
      } catch (textError) {
        console.warn('PDF text layer unavailable', textError);
      }
      setInfo(L.page + ' ' + pageNumber + ' ' + L.of + ' ' + pdf.numPages);
      if (zoomLevel) zoomLevel.textContent = Math.round(scale * 100) + '%';
      status.hidden = true;
    };

    const applyPdfSearch = () => {
      const query = (searchInput.value || '').trim().toLowerCase();
      const spans = Array.from(textLayer.querySelectorAll('span'));
      let matches = 0;
      spans.forEach((span) => {
        span.classList.remove('pdf-search-hit');
        if (!query) return;
        if ((span.textContent || '').toLowerCase().includes(query)) {
          span.classList.add('pdf-search-hit');
          matches += 1;
        }
      });
      searchStatus.textContent = query ? (matches ? matches + ' ' + L.matches : L.noMatches) : '';
    };
    searchInput.addEventListener('input', applyPdfSearch);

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

  const loadEpub = async () => {
    if (!window.ePub) throw new Error('epub.js not loaded');
    showNav(true);
    showFont(true);
    showZoom(false);

    // epub.js sizes its iframe against the container: without a real height the
    // viewport collapses and the book never becomes visible. The container also
    // has to scroll, because the reader uses the scrolled-doc flow.
    viewer.classList.add('epub-viewer');
    viewer.style.height = 'calc(100dvh - 260px)';
    viewer.style.minHeight = '420px';
    viewer.style.padding = '0';
    viewer.style.overflow = 'auto';
    viewer.style.overflowX = 'hidden';
    viewer.style.background = 'var(--color-paper)';

    const book = ePub(url);
    const rendition = book.renderTo(viewer, {
      width: '100%',
      height: '100%',
      spread: 'none',
      flow: 'scrolled-doc',
      manager: 'default',
      allowScriptedContent: false
    });

    // Note: paginated flow in this epub.js build doubles the view width on the
    // first page turn, clipping text and centred images, so we scroll instead.
    rendition.themes.default({
      'html': { 'overflow-x': 'hidden' },
      'body': {
        'font-family': "'Geist', ui-sans-serif, system-ui, sans-serif",
        'line-height': '1.75',
        'color': '#231f1b',
        'background': '#f7f2e8',
        'box-sizing': 'border-box',
        'max-width': '72ch !important',
        'margin': '0 auto !important',
        'padding': '2.5rem 1.5rem !important',
        'overflow-x': 'hidden'
      },
      'p': { 'max-width': 'none' },
      'img': { 'max-width': '100% !important', 'height': 'auto !important' }
    });

    // epub.js clips its stage; in scrolled-doc the stage itself has to scroll.
    rendition.on('attached', () => {
      const stage = viewer.querySelector('.epub-container');
      if (stage) {
        stage.style.overflowY = 'auto';
        stage.style.overflowX = 'hidden';
      }
    });

    const setEpubFont = (scale) => {
      try {
        rendition.themes.fontSize(Math.round(scale * 100) + '%');
      } catch (e) {}
    };
    fontHook = setEpubFont;
    setEpubFont(fontScale);

    // book.ready only settles when the archive, package and navigation are all
    // parsed; surface an archive failure instead of waiting forever.
    const openFailed = new Promise((resolve, reject) => {
      book.on('openFailed', (err) => reject(err instanceof Error ? err : new Error('EPUB open failed')));
    });
    await Promise.race([book.ready, openFailed]);

    const spineItems = (book.spine && book.spine.spineItems) || [];
    const sections = spineItems.length || 1;
    const stripHash = (href) => String(href || '').split('#')[0];

    // Flatten the navigation document into a single list with depth levels.
    const tocEntries = [];
    const walk = (items, depth) => {
      for (const item of items || []) {
        tocEntries.push({
          label: String(item.label || '').trim() || (L.chapter + ' ' + (tocEntries.length + 1)),
          href: item.href || '',
          depth
        });
        if (item.subitems && item.subitems.length) walk(item.subitems, depth + 1);
      }
    };
    walk(book.navigation && book.navigation.toc, 0);

    if (!tocEntries.length) {
      spineItems.forEach((item, i) => {
        tocEntries.push({ label: L.chapter + ' ' + (i + 1), href: item.href, depth: 0 });
      });
    }

    tocList.innerHTML = '';
    for (const entry of tocEntries) {
      if (!entry.href) continue;
      const li = document.createElement('li');
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.textContent = entry.label;
      btn.dataset.href = stripHash(entry.href);
      btn.style.setProperty('--depth', String(entry.depth || 0));
      btn.addEventListener('click', () => {
        tocDialog.close();
        rendition.display(entry.href).catch((err) => console.error('EPUB display failed', err));
      });
      li.appendChild(btn);
      tocList.appendChild(li);
    }
    tocOpen.hidden = !tocList.children.length;
    tocOpen.onclick = () => tocDialog.showModal();
    tocClose.onclick = () => tocDialog.close();
    tocDialog.addEventListener('click', (ev) => { if (ev.target === tocDialog) tocDialog.close(); });

    // The stage scrolls, so page turns are scroll steps; at the edges the
    // rendition moves to the neighbouring section.
    const stageEl = () => viewer.querySelector('.epub-container');
    const go = (delta) => {
      const stage = stageEl();
      if (stage) {
        const max = stage.scrollHeight - stage.clientHeight;
        const step = Math.max(160, stage.clientHeight - 64);
        if (delta > 0 && stage.scrollTop < max - 4) {
          stage.scrollTop = Math.min(max, stage.scrollTop + step);
          return;
        }
        if (delta < 0 && stage.scrollTop > 4) {
          stage.scrollTop = Math.max(0, stage.scrollTop - step);
          return;
        }
      }
      const action = delta < 0 ? rendition.prev : rendition.next;
      Promise.resolve(action.call(rendition)).catch((err) => console.error('EPUB navigation failed', err));
    };
    prev.onclick = () => go(-1);
    next.onclick = () => go(1);
    document.addEventListener('keydown', (ev) => {
      if (ev.key === 'ArrowLeft') { ev.preventDefault(); go(-1); }
      if (ev.key === 'ArrowRight') { ev.preventDefault(); go(1); }
    });

    let currentHref = '';
    rendition.on('relocated', (location) => {
      const start = (location && location.start) || {};
      const href = stripHash(start.href);
      if (href && href !== currentHref) {
        currentHref = href;
        const stage = viewer.querySelector('.epub-container');
        if (stage) stage.scrollTop = 0;
        tocList.querySelectorAll('button').forEach((btn) => {
          if (btn.dataset.href === href) btn.classList.add('active');
          else btn.classList.remove('active');
        });
      }
      const index = typeof start.index === 'number' ? start.index : 0;
      setInfo(L.chapter + ' ' + (index + 1) + ' ' + L.of + ' ' + sections);
      status.hidden = true;
    });
    rendition.on('rendered', () => { status.hidden = true; });

    // The text lives in an iframe whose document cannot scroll on its own, so
    // wheel and touch have to be forwarded to the scrolling stage.
    rendition.on('rendered', (section, view) => {
      const doc = (view && view.contents && view.contents.document)
        || (rendition.getContents()[0] && rendition.getContents()[0].document);
      if (!doc || doc.__msReaderScroll) return;
      doc.__msReaderScroll = true;

      const scrollBy = (dy) => {
        const stage = stageEl();
        if (!stage) return;
        const max = stage.scrollHeight - stage.clientHeight;
        const next = Math.max(0, Math.min(max, stage.scrollTop + dy));
        if (next !== stage.scrollTop) stage.scrollTop = next;
      };

      doc.addEventListener('wheel', (ev) => {
        const stage = stageEl();
        if (!stage) return;
        const max = stage.scrollHeight - stage.clientHeight;
        if ((ev.deltaY > 0 && stage.scrollTop < max - 1) || (ev.deltaY < 0 && stage.scrollTop > 1)) {
          ev.preventDefault();
          scrollBy(ev.deltaY);
        }
      }, { passive: false });

      let lastY = null;
      doc.addEventListener('touchstart', (ev) => { lastY = ev.touches[0].clientY; }, { passive: true });
      doc.addEventListener('touchmove', (ev) => {
        if (lastY === null) return;
        const y = ev.touches[0].clientY;
        const dy = lastY - y;
        lastY = y;
        const stage = stageEl();
        if (!stage) return;
        const max = stage.scrollHeight - stage.clientHeight;
        if ((dy > 0 && stage.scrollTop < max - 1) || (dy < 0 && stage.scrollTop > 1)) {
          ev.preventDefault();
          scrollBy(dy);
        }
      }, { passive: false });
      doc.addEventListener('touchend', () => { lastY = null; }, { passive: true });
    });
    rendition.on('error', (err) => {
      console.error('EPUB rendition error', err);
      fail('');
    });

    await rendition.display();
    status.hidden = true;
  };

  (async () => {
    try {
      if (type === 'txt') await loadTxt();
      else if (type === 'pdf') await loadPdf();
      else await loadEpub();
    } catch (err) {
      console.error('Reader error', err);
      if (location.protocol === 'file:') fail(L.fileError);
      else fail('');
    }
  })();
})();
