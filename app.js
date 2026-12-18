(() => {
  const search = document.querySelector('#search');
  const group = document.querySelector('#group');
  const count = document.querySelector('#essay-count');
  if (!search || !group || !count) return;

  const lang = document.documentElement.lang === 'it' ? 'it' : 'en';
  const copy = {
    one: lang === 'it' ? '1 saggio' : '1 essay',
    many: lang === 'it' ? ' saggi' : ' essays',
    loading: lang === 'it' ? 'Caricamento indice full-text…' : 'Loading full-text index…',
    ready: lang === 'it' ? 'Testo completo attivo · {indexed} su {total} testi indicizzati' : 'Full text on · {indexed} of {total} texts indexed',
    idle: lang === 'it' ? 'Testo completo non attivo · {indexed} su {total} testi indicizzati' : 'Full text off · {indexed} of {total} texts indexed',
    error: lang === 'it' ? 'Ricerca full-text non disponibile.' : 'Full-text search unavailable.',
    hint: lang === 'it' ? '2 voci senza file locale non sono indicizzabili.' : '2 entries without a local file cannot be indexed.',
    snippet: lang === 'it' ? 'Testo completo' : 'Full text',
    showMore: lang === 'it' ? 'Mostra altri {n}' : 'Show {n} more',
    sorted: lang === 'it' ? 'Risultati ordinati' : 'Sorted results',
    reset: lang === 'it' ? 'Azzera filtri' : 'Reset filters',
    searchChip: lang === 'it' ? 'Cerca' : 'Search',
    year: lang === 'it' ? 'Anno' : 'Year',
    type: lang === 'it' ? 'Tipo' : 'Type',
    license: lang === 'it' ? 'Licenza' : 'Licence',
    group: lang === 'it' ? 'Opera' : 'Work',
    fulltext: lang === 'it' ? 'Testo completo' : 'Full text',
    more: lang === 'it' ? 'Altri filtri' : 'More filters',
  };

  const year = document.querySelector('#year');
  const type = document.querySelector('#type');
  const license = document.querySelector('#license');
  const sort = document.querySelector('#sort');
  const detailsPanel = document.querySelector('#filter-disclosure');
  const advancedCount = document.querySelector('#advanced-count');
  const activeFilters = document.querySelector('#active-filters');
  const resetButton = document.querySelector('#reset-filters');
  const fulltextCheck = document.querySelector('#fulltext');
  const fulltextStatus = document.querySelector('#fulltext-status');
  const empty = document.querySelector('#empty-state');
  const emptyReset = document.querySelector('#empty-reset');
  const loadMore = document.querySelector('#load-more');
  const sortedResults = document.querySelector('#sorted-results');
  const sortedList = document.querySelector('#sorted-list');
  const sortedHeading = document.querySelector('#sorted-heading');
  const items = Array.from(document.querySelectorAll('.essay'));
  const sections = Array.from(document.querySelectorAll('.essay-group'));
  const root = document.body.dataset.root || '';
  const PAGE_SIZE = 24;
  let visibleLimit = PAGE_SIZE;

  const originalIndex = new Map(items.map((item, index) => [item, index]));
  const groupContainers = new Map();
  sections.forEach((section) => {
    const groupName = section.dataset.groupSection;
    const container = section.querySelector('.container');
    if (groupName && container) groupContainers.set(groupName, container);
  });

  const descData = new Map();
  items.forEach((item) => {
    const descEl = item.querySelector('.essay__desc');
    if (descEl) descData.set(item, { el: descEl, text: descEl.textContent || '' });
  });

  const params = new URLSearchParams(location.search);
  const setSelect = (el, key) => {
    if (!el) return;
    const value = params.get(key);
    if (value && Array.from(el.options).some((option) => option.value === value)) el.value = value;
  };
  if (params.get('q')) search.value = params.get('q');
  setSelect(group, 'group');
  setSelect(year, 'year');
  setSelect(type, 'type');
  setSelect(license, 'license');
  setSelect(sort, 'sort');
  if (params.get('fulltext') === '1' && fulltextCheck) fulltextCheck.checked = true;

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

  const indexedCount = () => (fulltextIndex ? Object.keys(fulltextIndex).length : 0);
  const setFulltextStatus = (state) => {
    if (!fulltextStatus) return;
    if (state === 'loading') {
      fulltextStatus.textContent = copy.loading;
      return;
    }
    if (state === 'error') {
      fulltextStatus.textContent = copy.error;
      return;
    }
    if (!fulltextIndex) {
      fulltextStatus.textContent = '';
      return;
    }
    const active = Boolean(fulltextCheck && fulltextCheck.checked);
    const template = active ? copy.ready : copy.idle;
    fulltextStatus.textContent = template.replace('{indexed}', indexedCount()).replace('{total}', items.length);
    fulltextStatus.title = copy.hint;
  };

  const loadFulltext = () => {
    if (fulltextIndex) return Promise.resolve(fulltextIndex);
    if (fulltextPromise) return fulltextPromise;
    setFulltextStatus('loading');
    if (fulltextCheck) fulltextCheck.disabled = true;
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
        if (fulltextCheck) fulltextCheck.disabled = false;
        setFulltextStatus('ready');
        if (window.msTrack) window.msTrack('fulltext_loaded', { texts: indexedCount() });
        return fulltextIndex;
      } catch (error) {
        fulltextPromise = null;
        if (fulltextCheck) { fulltextCheck.disabled = false; fulltextCheck.checked = false; }
        setFulltextStatus('error');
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
  const selectedText = (el, fallback = '') => {
    if (!el || !el.value) return fallback;
    const option = Array.from(el.options).find((o) => o.value === el.value);
    return option ? option.textContent : el.value;
  };

  const restoreGroupPlacement = () => {
    if (!sortedResults) return;
    sortedResults.hidden = true;
    items.sort((a, b) => (originalIndex.get(a) || 0) - (originalIndex.get(b) || 0)).forEach((item) => {
      const container = groupContainers.get(item.dataset.group);
      if (container) container.appendChild(item);
    });
    sections.forEach((section) => { section.hidden = false; });
  };

  const applySortPlacement = () => {
    if (!sort || !sort.value || !sortedResults || !sortedList) {
      restoreGroupPlacement();
      return;
    }
    const list = [...items];
    list.sort((a, b) => {
      if (sort.value === 'year-desc') return yearOf(b) - yearOf(a) || titleOf(a).localeCompare(titleOf(b));
      if (sort.value === 'year-asc') return yearOf(a) - yearOf(b) || titleOf(a).localeCompare(titleOf(b));
      return titleOf(a).localeCompare(titleOf(b));
    });
    list.forEach((item) => sortedList.appendChild(item));
    sortedResults.hidden = false;
    sections.forEach((section) => { section.hidden = true; });
    if (sortedHeading) sortedHeading.textContent = copy.sorted;
  };

  const renderChips = () => {
    if (!activeFilters) return;
    const chips = [];
    const add = (key, label) => chips.push(`<button type="button" class="filter-chip" data-clear="${key}">${escapeHtml(label)} <span aria-hidden="true">×</span></button>`);
    if (search.value.trim()) add('search', copy.searchChip + ': ' + search.value.trim());
    if (group.value) add('group', copy.group + ': ' + selectedText(group));
    if (year && year.value) add('year', copy.year + ': ' + year.value);
    if (type && type.value) add('type', copy.type + ': ' + selectedText(type));
    if (license && license.value) add('license', copy.license + ': ' + selectedText(license));
    if (fulltextCheck && fulltextCheck.checked) add('fulltext', copy.fulltext);
    activeFilters.innerHTML = chips.join('');
    if (advancedCount) {
      const extra = [year?.value, type?.value, license?.value, fulltextCheck?.checked].filter(Boolean).length;
      advancedCount.textContent = extra ? '(' + extra + ')' : '';
    }
    if (detailsPanel) {
      const extra = [year?.value, type?.value, license?.value, fulltextCheck?.checked].filter(Boolean).length;
      const summary = detailsPanel.querySelector('summary');
      if (summary) summary.textContent = copy.more + (extra ? ' (' + extra + ')' : '');
    }
  };

  const syncUrl = () => {
    const next = new URLSearchParams();
    if (search.value.trim()) next.set('q', search.value.trim());
    if (group.value) next.set('group', group.value);
    if (year && year.value) next.set('year', year.value);
    if (type && type.value) next.set('type', type.value);
    if (license && license.value) next.set('license', license.value);
    if (sort && sort.value) next.set('sort', sort.value);
    if (fulltextCheck && fulltextCheck.checked) next.set('fulltext', '1');
    const query = next.toString();
    history.replaceState(null, '', location.pathname + (query ? '?' + query : '') + location.hash);
  };

  const apply = (resetPage = false) => {
    if (resetPage) visibleLimit = PAGE_SIZE;
    const q = search.value.trim().toLowerCase();
    const tokens = tokenize(q);
    const g = group.value;
    const y = year ? year.value : '';
    const ty = type ? type.value : '';
    const lic = license ? license.value : '';
    const useFulltext = Boolean(fulltextCheck && fulltextCheck.checked && fulltextIndex);
    const sortedMode = Boolean(sort && sort.value);
    applySortPlacement();

    const matched = [];
    const order = sortedMode && sortedList ? Array.from(sortedList.querySelectorAll('.essay')) : items;
    order.forEach((item) => {
      const meta = item.dataset.search || '';
      const ft = useFulltext ? (fulltextIndex[item.dataset.slug] || '').toLowerCase() : '';
      const haystack = ft ? meta + ' ' + ft : meta;
      const matches =
        (!g || item.dataset.group === g) &&
        (!y || item.dataset.year === y) &&
        (!ty || item.dataset.type === ty) &&
        (!lic || item.dataset.license === lic) &&
        (!tokens.length || tokens.every((token) => haystack.includes(token)));
      if (matches) matched.push(item);
      item._matches = matches;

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
          snippetHtml = `<strong>${escapeHtml(copy.snippet)}:</strong> ${highlight(excerpt, tokens)}`;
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

    const visibleSet = new Set(matched.slice(0, visibleLimit));
    items.forEach((item) => { item.hidden = !visibleSet.has(item); });

    if (sortedMode) {
      sections.forEach((section) => { section.hidden = true; });
      if (sortedResults) sortedResults.hidden = matched.length === 0;
    } else {
      sections.forEach((section) => {
        const any = Array.from(section.querySelectorAll('.essay')).some((item) => visibleSet.has(item));
        section.hidden = !any;
      });
    }

    const visible = matched.length;
    if (empty) empty.hidden = visible !== 0;
    count.textContent = visible === 1 ? copy.one : visible + copy.many;
    if (loadMore) {
      const remaining = Math.max(0, matched.length - visibleLimit);
      loadMore.hidden = remaining === 0;
      loadMore.textContent = copy.showMore.replace('{n}', Math.min(PAGE_SIZE, remaining));
    }

    if (visible === 0 && q) {
      const signature = q + '|' + useFulltext;
      if (signature !== lastEmptyQuery) {
        lastEmptyQuery = signature;
        if (window.msTrack) window.msTrack('search_no_results', { query: q, fulltext: useFulltext });
      }
    } else if (visible > 0) {
      lastEmptyQuery = '';
    }
    renderChips();
    syncUrl();
  };

  const resetFilters = () => {
    search.value = '';
    group.value = '';
    if (year) year.value = '';
    if (type) type.value = '';
    if (license) license.value = '';
    if (sort) sort.value = '';
    if (fulltextCheck) fulltextCheck.checked = false;
    apply(true);
    setFulltextStatus('ready');
  };

  [search, group, year, type, license].forEach((el) => {
    if (!el) return;
    el.addEventListener('input', () => apply(true));
    el.addEventListener('change', () => apply(true));
  });
  if (sort) sort.addEventListener('change', () => apply(true));
  if (fulltextCheck) {
    fulltextCheck.addEventListener('change', async () => {
      if (fulltextCheck.checked) await loadFulltext();
      apply(true);
    });
  }
  if (resetButton) resetButton.addEventListener('click', resetFilters);
  if (emptyReset) emptyReset.addEventListener('click', resetFilters);
  if (loadMore) loadMore.addEventListener('click', () => { visibleLimit += PAGE_SIZE; apply(false); });
  if (activeFilters) {
    activeFilters.addEventListener('click', (event) => {
      const button = event.target.closest('[data-clear]');
      if (!button) return;
      const key = button.dataset.clear;
      if (key === 'search') search.value = '';
      if (key === 'group') group.value = '';
      if (key === 'year' && year) year.value = '';
      if (key === 'type' && type) type.value = '';
      if (key === 'license' && license) license.value = '';
      if (key === 'fulltext' && fulltextCheck) fulltextCheck.checked = false;
      apply(true);
      setFulltextStatus('ready');
    });
  }

  apply(true);
  if (fulltextCheck && fulltextCheck.checked) {
    loadFulltext().then(() => apply(true));
  }
})();
