(() => {
  const buttons = document.querySelectorAll('[data-copy-target]');
  if (!buttons.length) return;

  const copyText = async (text) => {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
      return;
    }
    const area = document.createElement('textarea');
    area.value = text;
    area.setAttribute('readonly', '');
    area.style.position = 'fixed';
    area.style.opacity = '0';
    document.body.appendChild(area);
    area.select();
    document.execCommand('copy');
    area.remove();
  };

  buttons.forEach((button) => {
    button.addEventListener('click', async () => {
      const target = document.getElementById(button.dataset.copyTarget || '');
      if (!target) return;
      const original = button.textContent;
      const status = document.getElementById('copy-status');
      try {
        await copyText(target.textContent);
        const message = button.dataset.copied || 'Copied';
        button.textContent = message;
        if (status) status.textContent = message;
        const slug = document.querySelector('.detail-article')?.dataset.slug || '';
        if (window.msTrack) window.msTrack('essay_cite', { slug, format: target.id });
      } catch (error) {
        button.textContent = original;
        if (status) status.textContent = button.dataset.copyError || 'Copy failed — select the text and copy it manually.';
      }
      setTimeout(() => { button.textContent = original; }, 1800);
    });
  });
})();
