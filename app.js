(() => {
  const search = document.querySelector('#search');
  const group = document.querySelector('#group');
  const count = document.querySelector('#essay-count');
  if (!search || !group || !count) return;
  const lang = document.documentElement.lang === 'it' ? 'it' : 'en';
  const one = lang === 'it' ? '1 saggio' : '1 essay';
  const many = lang === 'it' ? ' saggi' : ' essays';
  const items = Array.from(document.querySelectorAll('.essay'));
  const sections = Array.from(document.querySelectorAll('.essay-group'));

  const apply = () => {
    const q = search.value.trim().toLowerCase();
    const g = group.value;
    let visible = 0;
    items.forEach((item) => {
      const matches = (!g || item.dataset.group === g) && (!q || item.dataset.search.includes(q));
      item.hidden = !matches;
      if (matches) visible += 1;
    });
    sections.forEach((section) => {
      const any = Array.from(section.querySelectorAll('.essay')).some((item) => !item.hidden);
      section.hidden = !any;
    });
    count.textContent = visible === 1 ? one : visible + many;
  };

  search.addEventListener('input', apply);
  group.addEventListener('change', apply);
  apply();
})();
