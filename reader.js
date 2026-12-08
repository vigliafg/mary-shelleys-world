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
    if (!window.JSZip) throw new Error('JSZip');
    const res = await fetch(url);
    if (!res.ok) throw new Error(res.status + ' ' + res.statusText);
    const zip = await JSZip.loadAsync(await res.arrayBuffer());
    const containerFile = zip.file('META-INF/container.xml');
    if (!containerFile) throw new Error('container.xml');
    const container = parseXml(await containerFile.async('string'));
    const rootfile = tags(container, 'rootfile')[0];
    if (!rootfile) throw new Error('rootfile');
    const opfPath = rootfile.getAttribute('full-path');
    const opfDir = opfPath.includes('/') ? opfPath.slice(0, opfPath.lastIndexOf('/') + 1) : '';
    const opfFile = zip.file(opfPath);
    if (!opfFile) throw new Error('opf');
    const opf = parseXml(await opfFile.async('string'));
    const manifest = {};
    for (const it of tags(opf, 'item')) manifest[it.getAttribute('id')] = { id: it.getAttribute('id'), href: it.getAttribute('href'), type: it.getAttribute('media-type') };
    const spine = tags(opf, 'itemref').map((x) => manifest[x.getAttribute('idref')]).filter(Boolean);
    let chapters = [];
    for (const item of spine) {
      if (!item.href) continue;
      const path = normalizePath(opfDir, item.href);
      const zf = zip.file(path);
      if (!zf) continue;
      const doc = new DOMParser().parseFromString(await zf.async('string'), 'text/html');
      doc.querySelectorAll('script,style,link,iframe,object,embed').forEach((n) => n.remove());
      doc.querySelectorAll('.pg-boilerplate, #pg-header, #pg-footer, #pg-machine-header, #pg-end-separator, header.pgheader, footer.pgheader').forEach((n) => n.remove());
      for (const el of Array.from(doc.body.querySelectorAll('div,section,header,footer,p'))) {
        const tx = (el.textContent || '').replace(/\s+/g, ' ').trim();
        if (/^(The Project Gutenberg eBook of|This eBook is for the use of anyone|\*\*\* END OF THE PROJECT GUTENBERG|THE FULL PROJECT GUTENBERG|Updated editions will replace)/i.test(tx)) el.remove();
      }
      const chapterDir = path.includes('/') ? path.slice(0, path.lastIndexOf('/') + 1) : '';
      for (const img of Array.from(doc.querySelectorAll('img'))) {
        const src = img.getAttribute('src');
        if (!src) { img.remove(); continue; }
        const target = normalizePath(chapterDir, src);
        const imgFile = zip.file(target);
        if (!imgFile) { img.remove(); continue; }
        const blob = await imgFile.async('blob');
        const ext = (target.split('.').pop() || 'png').toLowerCase();
        const mime = ext === 'jpg' ? 'image/jpeg' : 'image/' + ext;
        img.src = URL.createObjectURL(new Blob([blob], { type: mime }));
        img.removeAttribute('srcset');
        img.removeAttribute('width');
        img.removeAttribute('height');
      }
      doc.querySelectorAll('a[href]').forEach((a) => { if (!/^https?:/i.test(a.getAttribute('href'))) a.removeAttribute('href'); });
      const bodyText = (doc.body.textContent || '').replace(/\s+/g, ' ').trim();
      const hasImage = !!doc.body.querySelector('img');
      if (!bodyText && !hasImage) continue;
      if ((/^cover$/i.test((doc.title || '').trim()) || bodyText.length < 20) && hasImage) continue;
      if (/^(the full project gutenberg|project gutenberg license)/i.test(bodyText)) continue;
      const headingEl = doc.body.querySelector('h1,h2,h3');
      chapters.push({ path: path.toLowerCase(), heading: headingEl ? headingEl.textContent.trim() : '', body: doc.body });
    }
    if (!chapters.length) throw new Error('no chapters');

    const pathDir = (p) => p.includes('/') ? p.slice(0, p.lastIndexOf('/') + 1) : '';
    const pathToIndex = new Map(chapters.map((c, i) => [c.path, i]));
    const tocRaw = [];

    const navItem = tags(opf, 'item').find((it) => (it.getAttribute('properties') || '').split(/\s+/).includes('nav'));
    if (navItem) {
      const navPath = normalizePath(opfDir, navItem.getAttribute('href'));
      const navFile = zip.file(navPath);
      if (navFile) {
        const navDoc = new DOMParser().parseFromString(await navFile.async('string'), 'text/html');
        const navs = Array.from(navDoc.querySelectorAll('nav'));
        const navEl = navs.find((n) => ((n.getAttribute('epub:type') || '') + ' ' + (n.getAttribute('role') || '')).toLowerCase().includes('toc')) || navs[0];
        if (navEl) {
          const navDir = pathDir(navPath);
          for (const a of Array.from(navEl.querySelectorAll('a[href]'))) {
            const label = (a.textContent || '').replace(/\s+/g, ' ').trim();
            const href = a.getAttribute('href') || '';
            const hash = href.indexOf('#');
            const hrefPath = hash >= 0 ? href.slice(0, hash) : href;
            const fragment = hash >= 0 ? href.slice(hash + 1) : '';
            const resolved = normalizePath(navDir, hrefPath);
            if (!label || !pathToIndex.has(resolved.toLowerCase())) continue;
            let depth = 0;
            let par = a.parentElement;
            while (par && par !== navEl) { if (par.tagName === 'OL') depth += 1; par = par.parentElement; }
            tocRaw.push({ label, path: resolved.toLowerCase(), fragment, depth: Math.max(0, depth - 1) });
          }
        }
      }
    }

    if (!tocRaw.length) {
      const ncxItem = tags(opf, 'item').find((it) => /dtbncx/i.test(it.getAttribute('media-type') || '') || /\.ncx$/i.test(it.getAttribute('href') || ''));
      if (ncxItem) {
        const ncxPath = normalizePath(opfDir, ncxItem.getAttribute('href'));
        const ncxFile = zip.file(ncxPath);
        if (ncxFile) {
          const ncx = parseXml(await ncxFile.async('string'));
          const ncxDir = pathDir(ncxPath);
          for (const np of tags(ncx, 'navPoint')) {
            const textEl = tags(np, 'text')[0];
            const contentEl = tags(np, 'content')[0];
            if (!textEl || !contentEl) continue;
            const label = (textEl.textContent || '').replace(/\s+/g, ' ').trim();
            const src = contentEl.getAttribute('src') || '';
            const hash = src.indexOf('#');
            const srcPath = hash >= 0 ? src.slice(0, hash) : src;
            const fragment = hash >= 0 ? src.slice(hash + 1) : '';
            const resolved = normalizePath(ncxDir, srcPath);
            if (!label || !pathToIndex.has(resolved.toLowerCase())) continue;
            let depth = 0;
            let par = np.parentNode;
            while (par && par.localName === 'navPoint') { depth += 1; par = par.parentNode; }
            tocRaw.push({ label, path: resolved.toLowerCase(), fragment, depth });
          }
        }
      }
    }

    let tocEntries;
    if (tocRaw.length) {
      const byPath = new Map();
      for (const entry of tocRaw) {
        if (!byPath.has(entry.path)) byPath.set(entry.path, []);
        byPath.get(entry.path).push(entry);
      }
      const sections = [];
      for (const chapter of chapters) {
        const entries = byPath.get(chapter.path);
        if (entries && entries.length) {
          for (const entry of entries) sections.push({ body: chapter.body, heading: entry.label, fragment: entry.fragment, depth: entry.depth });
        } else {
          sections.push({ body: chapter.body, heading: chapter.heading, fragment: '', depth: 0 });
        }
      }
      if (sections.length) {
        chapters = sections;
        tocEntries = sections.map((s, i) => ({ label: s.heading || (L.chapter + ' ' + (i + 1)), index: i, fragment: s.fragment, depth: s.depth }));
      }
    }
    if (!tocEntries || !tocEntries.length) {
      tocEntries = chapters.map((c, i) => ({ label: c.heading || (L.chapter + ' ' + (i + 1)), index: i, fragment: '', depth: 0 }));
    }

    tocList.innerHTML = '';
    for (const entry of tocEntries) {
      const li = document.createElement('li');
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.textContent = entry.label;
      btn.style.setProperty('--depth', String(entry.depth || 0));
      btn.addEventListener('click', () => {
        idx = entry.index;
        render();
        tocDialog.close();
      });
      li.appendChild(btn);
      tocList.appendChild(li);
    }
    tocOpen.hidden = false;
    tocOpen.onclick = () => tocDialog.showModal();
    tocClose.onclick = () => tocDialog.close();
    tocDialog.addEventListener('click', (ev) => { if (ev.target === tocDialog) tocDialog.close(); });

    let idx = 0;
    const render = () => {
      viewer.innerHTML = '';
      const art = document.createElement('article');
      art.className = 'epub-chapter';
      const body = cutBody(chapters[idx].body, chapters[idx].fragment);
      for (const node of Array.from(body.childNodes)) art.appendChild(document.importNode(node, true));
      if (!art.querySelector('h1,h2,h3')) {
        const head = document.createElement('h1');
        head.textContent = chapters[idx].heading || (L.chapter + ' ' + (idx + 1));
        art.prepend(head);
      }
      viewer.appendChild(art);
      setInfo(L.chapter + ' ' + (idx + 1) + ' ' + L.of + ' ' + chapters.length);
      status.hidden = true;
      window.scrollTo({ top: 0, behavior: 'auto' });
    };
    showFont(true);
    showZoom(false);
    prev.onclick = () => { if (idx > 0) { idx -= 1; render(); } };
    next.onclick = () => { if (idx < chapters.length - 1) { idx += 1; render(); } };
    document.addEventListener('keydown', (ev) => {
      if (ev.key === 'ArrowLeft' && idx > 0) { idx -= 1; render(); }
      if (ev.key === 'ArrowRight' && idx < chapters.length - 1) { idx += 1; render(); }
    });
    render();
  };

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
