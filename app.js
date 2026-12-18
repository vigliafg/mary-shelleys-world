(() => {
  const search = document.querySelector('#search');
  const group = document.querySelector('#group');
  const count = document.querySelector('#essay-count');
  if (!search || !group || !count) return;

  const lang = document.documentElement.lang === 'it' ? 'it' : 'en';
  const labels = {
    one: lang === 'it' ? '1 saggio' : '1 essay',
    many: lang === 'it' ? ' saggi' : ' essays',
    loading: lang === 'it' ? 'Caricamento indice full-text…' : 'Loading full-text index…',
    ready: lang === 'it' ? ' testi indicizzati' : ' texts indexed',
    error: lang === 'it' ? 'Ricerca full-text non disponibile.' : 'Full-text search unavailable.',
    snippet: lang === 'it' ? 'Testo completo' : 'Full text',
  };
  const year = document.querySelector('#year');
  const type = document.querySelector('#type');
  const license = document.querySelector('#license');
  const sort = document.querySelector('#sort');
  const fulltextCheck = document.querySelector('#fulltext');
  const fulltextStatus = document.querySelector('#fulltext-status');
  const empty = document.querySelector('#empty-state');
  const items = Array.from(document.querySelectorAll('.essay'));
  const sections = Array.from(document.querySelectorAll('.essay-group'));
  const root = document.body.dataset.root || '';

  const descData = new Map();
  items.forEach((item) => {
    const descEl = item.querySelector('.essay__desc');
    if (descEl) descData.set(item, { el: descEl, text: descEl.textContent || '' });
  });

  const params = new URLSearchParams(location.search);
  [['group', group], ['year', year], ['type', type], ['license', license]].forEach(([key, el]) => {
    if (!el) return;
    const value = params.get(key);
    if (value && Array.from(el.options).some((option) => option.value === value)) el.value = value;
  });

  const escapeHtml = (value) => String(value).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const tokenize = (value) => Array.from(new Set(String(value || '').trim().toLowerCase().split(/\s+/).filter(Boolean)));
  const highlight = (text, tokens) => {
    if (!tokens.length) return escapeHtml(text);
    const escaped = tokens.map((token) => token.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).sort((a, b) => b.length - a.length).join('|');
    const re = new RegExp(`(${escaped})`, 'gi');
    return String(text).split(re).map((part, index) => (index % 2 === 1 ? `<mark>${escapeHtml(part)}</mark>` : escapeHtml(part))).join('');
  };

  let fulltextIndex = null;
  let fulltextPromise = null;
  let lastEmptyQuery = '';

  const setFulltextStatus = (text) => {
    if (fulltextStatus) fulltextStatus.textContent = text || '';
  };

  const loadFulltext = () => {
    if (fulltextIndex) return Promise.resolve(fulltextIndex);
    if (fulltextPromise) return fulltextPromise;
    setFulltextStatus(labels.loading);
    fulltextPromise = (async () => {
      try {
        const response = await fetch(root + 'data/fulltext.json.gz');
        if (!response.ok) throw new Error('HTTP ' + response.status);
        let text;
        const encoding = response.headers.get('content-encoding') || '';
        if (encoding.includes('gzip')) {
          text = await response.text();
        } else {
          if (typeof DecompressionStream === 'undefined') throw new Error('DecompressionStream unavailable');
          const stream = response.body.pipeThrough(new DecompressionStream('gzip'));
          text = await new Response(stream).text();
        }
        fulltextIndex = JSON.parse(text);
        setFulltextStatus(String(Object.keys(fulltextIndex).length) + labels.ready);
        if (window.msTrack) window.msTrack('fulltext_loaded', { texts: Object.keys(fulltextIndex).length });
        return fulltextIndex;
      } catch (error) {
        fulltextPromise = null;
        setFulltextStatus(labels.error);
        if (fulltextCheck) fulltextCheck.checked = false;
        if (window.msTrack) window.msTrack('fulltext_error', { message: String(error.message || error) });
        return null;
      }
    })();
    return fulltextPromise;
  };

  const yearOf = (item) => {
    const match = String(item.dataset.year || '').match(/\d{4}/);
    return match ? parseInt(match[0], 10) : 0;
  };
  const titleOf = (item) => (item.querySelector('h3')?.textContent || '').toLocaleLowerCase();

  const sortItems = () => {
    if (!sort || !sort.value) return;
    sections.forEach((section) => {
      const container = section.querySelector('.container');
      if (!container) return;
      const list = Array.from(container.querySelectorAll('.essay'));
      list.sort((a, b) => {
        if (sort.value === 'year-desc') return yearOf(b) - yearOf(a) || titleOf(a).localeCompare(titleOf(b));
        if (sort.value === 'year-asc') return yearOf(a) - yearOf(b) || titleOf(a).localeCompare(titleOf(b));
        return titleOf(a).localeCompare(titleOf(b));
      });
      list.forEach((item) => container.appendChild(item));
    });
  };

  const apply = () => {
    const q = search.value.trim().toLowerCase();
    const tokens = tokenize(q);
    const g = group.value;
    const y = year ? year.value : '';
    const ty = type ? type.value : '';
    const lic = license ? license.value : '';
    const useFulltext = Boolean(fulltextCheck && fulltextCheck.checked && fulltextIndex);
    let visible = 0;

    items.forEach((item) => {
      const meta = item.dataset.search || '';
      const ft = useFulltext ? (fulltextIndex[item.dataset.slug] || '').toLowerCase() : '';
      const haystack = ft ? meta + ' ' + ft : meta;
      const matches =
        (!g || item.dataset.group === g) &&
        (!y || item.dataset.year === y) &&
        (!ty || item.dataset.type === ty) &&
        (!lic || item.dataset.license === lic) &&
        (!tokens.length || tokens.every((token) => haystack.includes(token)));
      item.hidden = !matches;
      if (matches) visible += 1;

      const data = descData.get(item);
      const snippet = item.querySelector('.essay__snippet');
      if (data) {
        data.el.innerHTML = tokens.length ? highlight(data.text, tokens) : escapeHtml(data.text);
      }
      let snippetHtml = '';
      if (useFulltext && tokens.length && ft) {
        const phraseIndex = ft.indexOf(q);
        let index = phraseIndex;
        if (index < 0) {
          for (const token of tokens) {
            const found = ft.indexOf(token);
            if (found >= 0) { index = found; break; }
          }
        }
        if (index >= 0) {
          const start = Math.max(0, index - 110);
          const end = Math.min(ft.length, index + 170);
          const excerpt = (start > 0 ? '…' : '') + ft.slice(start, end) + (end < ft.length ? '…' : '');
          snippetHtml = `<strong>${escapeHtml(labels.snippet)}:</strong> ${highlight(excerpt, tokens)}`;
        }
      }
      if (snippet) {
        snippet.hidden = !snippetHtml;
        snippet.innerHTML = snippetHtml;
      } else if (snippetHtml && data) {
        const el = document.createElement('p');
        el.className = 'essay__snippet';
        el.innerHTML = snippetHtml;
        data.el.insertAdjacentElement('afterend', el);
      }
    });

    sections.forEach((section) => {
      const any = Array.from(section.querySelectorAll('.essay')).some((item) => !item.hidden);
      section.hidden = !any;
    });

    if (empty) empty.hidden = visible !== 0;
    count.textContent = visible === 1 ? labels.one : visible + labels.many;

    if (visible === 0 && q) {
      const signature = q + '|' + useFulltext;
      if (signature !== lastEmptyQuery) {
        lastEmptyQuery = signature;
        if (window.msTrack) window.msTrack('search_no_results', { query: q, fulltext: useFulltext });
      }
    } else if (visible > 0) {
      lastEmptyQuery = '';
    }
  };

  [search, group, year, type, license].forEach((el) => {
    if (!el) return;
    el.addEventListener('input', apply);
    el.addEventListener('change', apply);
  });
  if (sort) sort.addEventListener('change', () => { sortItems(); apply(); });
  if (fulltextCheck) {
    fulltextCheck.addEventListener('change', async () => {
      if (fulltextCheck.checked) await loadFulltext();
      apply();
    });
  }

  apply();
})();
