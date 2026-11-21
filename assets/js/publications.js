document.addEventListener('DOMContentLoaded', () => {
  const bibtexBlocks = document.querySelectorAll('.publication-bibtex');
  const copyButtons = document.querySelectorAll('.publication-copy-button');

  bibtexBlocks.forEach((block) => {
    block.addEventListener('toggle', async () => {
      const item = block.closest('.publication-item');
      if (item) {
        item.classList.toggle('bibtex-open', block.open);
      }

      if (!block.open) return;

      const pre = item ? item.querySelector('.publication-bibtex-content') : null;
      if (!pre || pre.dataset.loaded === 'true') return;

      try {
        const response = await fetch(pre.dataset.bibtexUrl);
        if (!response.ok) throw new Error('Failed to load BibTeX');

        pre.textContent = await response.text();
        pre.dataset.loaded = 'true';
      } catch (error) {
        pre.textContent = 'Unable to load BibTeX.';
      }
    });
  });

  copyButtons.forEach((button) => {
    button.addEventListener('click', async () => {
      const panel = button.closest('.publication-bibtex-panel');
      const pre = panel ? panel.querySelector('.publication-bibtex-content') : null;
      const status = panel ? panel.querySelector('.publication-copy-status') : null;
      if (!pre || !status) return;

      try {
        await navigator.clipboard.writeText(pre.textContent.trim());
        status.textContent = 'Copied';
        window.setTimeout(() => {
          status.textContent = '';
        }, 1600);
      } catch (error) {
        status.textContent = 'Unable to copy';
      }
    });
  });
});
