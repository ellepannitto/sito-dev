// About Language: the Valentine types the quotes, more or less like the real one.
// The type hits a fixed point; the carriage (paper and platen) slides left one character at a
// time; near the end of the line the bell rings; at the end the carriage is thrown back and the
// paper moves up one line. Click the machine (or press Enter on it) for the next quote, click a
// sheet to have that one typed.
document.addEventListener('DOMContentLoaded', () => {
  const machine = document.querySelector('.valentine');
  const sheets = [...document.querySelectorAll('.quote-sheet')];
  if (!machine || !sheets.length) return;
  const carriage = machine.querySelector('.v-carriage');
  const lines = machine.querySelector('.v-lines');
  const bell = machine.querySelector('.v-bell');
  const keys = [...machine.querySelectorAll('.vk:not(.vk-space)')];
  const space = machine.querySelector('.vk-space');
  const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const WIDTH = 26; // characters per line
  let current = -1, run = 0;

  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const quoteOf = (sheet) => {
    const by = sheet.querySelector('.quote-by');
    const text = [...sheet.children].filter((c) => c !== by).map((c) => c.textContent.trim()).join(' ');
    return { text, by: by ? by.textContent.trim() : '' };
  };
  // break into lines the way a typist would: never split a word unless it is longer than a line
  const wrap = (text) => {
    const out = [];
    let line = '';
    text.split(/\s+/).forEach((w) => {
      while (w.length > WIDTH) { if (line) { out.push(line); line = ''; } out.push(w.slice(0, WIDTH)); w = w.slice(WIDTH); }
      if (!w) return;
      if (!line) line = w;
      else if (line.length + 1 + w.length <= WIDTH) line += ' ' + w;
      else { out.push(line); line = w; }
    });
    if (line) out.push(line);
    return out;
  };
  const press = (ch) => {
    const k = ch === ' ' ? space : keys[(ch.toLowerCase().charCodeAt(0) * 7) % keys.length];
    if (!k) return;
    k.classList.add('down');
    setTimeout(() => k.classList.remove('down'), 70);
    if (ch !== ' ') { machine.classList.add('hit'); setTimeout(() => machine.classList.remove('hit'), 50); }
  };
  const setCol = (c, slow) => {
    carriage.classList.toggle('returning', !!slow);
    carriage.style.setProperty('--col', c);
  };
  const newLine = (cls) => {
    const d = document.createElement('div');
    d.className = 'v-line' + (cls ? ' ' + cls : '');
    lines.appendChild(d);
    return d;
  };

  async function type(i) {
    const me = ++run;
    current = (i + sheets.length) % sheets.length;
    sheets.forEach((s, j) => s.classList.toggle('on-roller', j === current));
    const q = quoteOf(sheets[current]);
    const body = wrap(q.text);
    const sig = wrap(q.by).map((l) => ' '.repeat(Math.max(0, WIDTH - l.length)) + l);
    lines.textContent = '';
    machine.classList.remove('done');
    if (still) {
      body.forEach((l) => { newLine().textContent = l; });
      newLine();
      sig.forEach((l) => { newLine('v-sig').textContent = l; });
      setCol(0);
      machine.classList.add('done');
      return;
    }
    setCol(0, true);
    await sleep(350);
    const all = [...body, '', ...sig];
    for (let n = 0; n < all.length; n++) {
      const text = all[n];
      const el = newLine(n > body.length ? 'v-sig' : '');
      let rang = false;
      for (let c = 0; c < text.length; c++) {
        if (me !== run) return;
        const ch = text[c];
        el.textContent += ch;
        press(ch);
        setCol(c + 1);
        if (!rang && c + 1 >= WIDTH - 5) { rang = true; bell.classList.add('ring'); setTimeout(() => bell.classList.remove('ring'), 500); }
        let ms = ch === ' ' ? (n > body.length && c < WIDTH - text.trim().length ? 18 : 55) : 45 + Math.random() * 70;
        if (/[.,;:!?]/.test(ch)) ms += 120 + Math.random() * 160;
        if (Math.random() < 0.03) ms += 250;
        await sleep(ms);
      }
      if (me !== run) return;
      await sleep(180);
      if (n < all.length - 1) { setCol(0, true); await sleep(420); }
    }
    machine.classList.add('done');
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
