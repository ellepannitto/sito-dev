// About Language: the Valentine types the quotes. Click it (or press Enter on it) for the next one,
// click a sheet to have that one typed.
document.addEventListener('DOMContentLoaded', () => {
  const machine = document.querySelector('.valentine');
  const sheets = [...document.querySelectorAll('.quote-sheet')];
  if (!machine || !sheets.length) return;
  const out = machine.querySelector('.v-text');
  const keys = [...machine.querySelectorAll('.vk:not(.vk-space)')];
  const space = machine.querySelector('.vk-space');
  const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let current = -1, timer = null;

  const quoteOf = (sheet) => {
    const by = sheet.querySelector('.quote-by');
    const text = [...sheet.children].filter((c) => c !== by).map((c) => c.textContent.trim()).join(' ');
    return { text, by: by ? by.textContent.trim() : '' };
  };
  const press = (ch) => {
    const k = ch === ' ' ? space : keys[(ch.charCodeAt(0) * 7) % keys.length];
    if (!k) return;
    k.classList.add('down');
    setTimeout(() => k.classList.remove('down'), 90);
  };

  function type(i) {
    clearTimeout(timer);
    current = (i + sheets.length) % sheets.length;
    sheets.forEach((s, j) => s.classList.toggle('on-roller', j === current));
    const q = quoteOf(sheets[current]);
    out.textContent = '';
    const body = document.createElement('span');
    const sig = document.createElement('span');
    sig.className = 'v-by';
    out.append(body, sig);
    machine.classList.remove('done');
    if (still) { body.textContent = q.text; sig.textContent = q.by; machine.classList.add('done'); return; }
    let n = 0;
    const step = () => {
      if (n < q.text.length) {
        const ch = q.text[n++];
        body.textContent += ch;
        press(ch);
        timer = setTimeout(step, ch === ' ' ? 30 : 22 + Math.random() * 30);
      } else if (!sig.textContent) {
        sig.textContent = q.by;
        machine.classList.add('done');
      }
    };
    step();
  }

  machine.addEventListener('click', () => type(current + 1));
  machine.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); type(current + 1); }
  });
  sheets.forEach((s, j) => {
    s.addEventListener('click', (e) => {
      if (e.target.closest('a')) return;
      type(j);
      machine.scrollIntoView({ behavior: still ? 'auto' : 'smooth', block: 'nearest' });
    });
  });
  setTimeout(() => type(0), 500);
});
