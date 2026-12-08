(() => {
  const body = document.body;
  const root = body.dataset.root || '';
  const lang = body.dataset.lang === 'it' ? 'it' : 'en';
  const params = new URLSearchParams(location.search);
  const file = params.get('file') || '';
  const type = (params.get('type') || '').toLowerCase();
  const title = params.get('title') || '';
  const back = params.get('back') || 'works';
  const otherReader = body.dataset.otherReader || '';

  const L = lang === 'it'
    ? { page: 'Pagina', chapter: 'Capitolo', of: 'di', words: 'parole', loading: 'Caricamento…', error: 'Impossibile aprire questo documento.', backWorks: 'Torna alle opere', backEssays: 'Torna ai saggi', openPdf: 'Se il PDF non compare, aprilo in una nuova scheda.' }
    : { page: 'Page', chapter: 'Chapter', of: 'of', words: 'words', loading: 'Loading…', error: 'This document could not be opened.', backWorks: 'Back to the works', backEssays: 'Back to the essays', openPdf: 'If the PDF does not appear, open it in a new tab.' };

  const viewer = document.getElementById('viewer');
  const status = document.getElementById('reader-status');
  const titleEl = document.getElementById('reader-title');
  const backEl = document.getElementById('reader-back');
  const downloadEl = document.getElementById('reader-download');
  const langEl = document.getElementById('reader-lang');
  const info = document.getElementById('page-info');
  const prev = document.getElementById('prev');
  const next = document.getElementById('next');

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

  const loadTxt = async () => {
    showNav(false);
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
  };

  const loadPdf = async () => {
    showNav(false);
    const note = document.createElement('p');
    note.className = 'pdf-note';
    note.append(L.openPdf + ' ');
    const a = document.createElement('a');
    a.href = url; a.target = '_blank'; a.rel = 'noopener'; a.download = '';
    a.textContent = 'PDF';
    note.appendChild(a);
    const obj = document.createElement('object');
    obj.className = 'pdf-object';
    obj.type = 'application/pdf';
    obj.data = url;
    const fallback = document.createElement('p');
    fallback.className = 'pdf-fallback';
    fallback.textContent = L.openPdf;
    obj.appendChild(fallback);
    viewer.append(note, obj);
    status.hidden = true;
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
    const spine = tags(opf, 'itemref').map((x) => manifest[x.getAttribute('idref')]).filter((x) => x && !/^pg-(header|footer)$/i.test(x.id || ''));
    const chapters = [];
    for (const item of spine) {
      if (!item.href) continue;
      const path = normalizePath(opfDir, item.href);
      const zf = zip.file(path);
      if (!zf) continue;
      const doc = new DOMParser().parseFromString(await zf.async('string'), 'text/html');
      doc.querySelectorAll('script,style,link,iframe,object,embed').forEach((n) => n.remove());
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
      if (/project gutenberg|gutenberg license|distributed proofreading/i.test(bodyText.slice(0, 500))) continue;
      const hasImage = !!doc.body.querySelector('img');
      if (!bodyText && !hasImage) continue;
      if ((/^cover$/i.test((doc.title || '').trim()) || bodyText.length < 20) && hasImage) continue;
      const headingEl = doc.body.querySelector('h1,h2,h3');
      chapters.push({ heading: headingEl ? headingEl.textContent.trim() : '', body: doc.body });
    }
    if (!chapters.length) throw new Error('no chapters');
    let idx = 0;
    const render = () => {
      viewer.innerHTML = '';
      const art = document.createElement('article');
      art.className = 'epub-chapter';
      for (const node of Array.from(chapters[idx].body.childNodes)) art.appendChild(document.importNode(node, true));
      if (!art.querySelector('h1,h2,h3')) {
        const head = document.createElement('h1');
        head.textContent = chapters[idx].heading || (L.chapter + ' ' + (idx + 1));
        art.prepend(head);
      }
      viewer.appendChild(art);
      setInfo(L.chapter + ' ' + (idx + 1) + ' ' + L.of + ' ' + chapters.length);
      status.hidden = true;
    };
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
      fail(err && err.message ? '(' + err.message + ')' : '');
    }
  })();
})();
