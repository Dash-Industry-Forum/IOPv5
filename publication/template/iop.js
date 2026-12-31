// Contents panel: folds sub-clauses, follows the reader, and can be made wider or narrower.
// Without this script the full contents list is shown.
const toc = document.getElementById('toc');
const store = {
  get: key => { try { return localStorage.getItem(key); } catch { return null; } },
  set: (key, value) => { try { localStorage.setItem(key, value); } catch { /* private mode */ } },
};

if (toc) {
  const open = (item, on) => {
    item.classList.toggle('open', on);
    item.querySelector(':scope > button').setAttribute('aria-expanded', on);
  };
  for (const item of toc.querySelectorAll('li:has(> ol)')) {
    const button = document.createElement('button');
    button.type = 'button';
    button.setAttribute('aria-label', `Sub-clauses of ${item.querySelector('.content')?.textContent ?? ''}`);
    button.addEventListener('click', () => open(item, !item.classList.contains('open')));
    item.prepend(button);
    open(item, false);
  }
  toc.classList.add('folds');

  // Mark the clause being read and unfold the path to it.
  const links = new Map([...toc.querySelectorAll('a[href^="#"]')].map(a => [decodeURIComponent(a.hash.slice(1)), a]));
  const heads = [...document.querySelectorAll('main :is(h2, h3, h4, h5, h6)[id]')].filter(h => links.has(h.id));
  let current, unfolded = [], waiting = false;
  const follow = () => {
    waiting = false;
    const head = heads.findLast(h => h.getBoundingClientRect().top < 120) ?? heads[0];
    if (!head || head === current) return;
    links.get(current?.id)?.removeAttribute('aria-current');
    current = head;
    const link = links.get(head.id);
    link.setAttribute('aria-current', 'location');
    const path = [];
    for (let li = link.closest('li'); li; li = li.parentElement.closest('li')) if (li.querySelector(':scope > button')) path.push(li);
    unfolded.filter(li => !path.includes(li)).forEach(li => open(li, false));
    unfolded = path.filter(li => unfolded.includes(li) || !li.classList.contains('open'));
    path.forEach(li => open(li, true));
    if (getComputedStyle(toc).position === 'fixed') {
      const box = link.getBoundingClientRect(), view = toc.getBoundingClientRect();
      if (box.top < view.top + 60 || box.bottom > view.bottom - 60) toc.scrollTop += box.top - view.top - view.height / 3;
    }
  };
  addEventListener('scroll', () => { if (!waiting) { waiting = true; requestAnimationFrame(follow); } }, {passive: true});
  follow();

  // Handle to change the width: drag, or arrow keys when it has the focus.
  const MIN = 12, MAX = 32, root = document.documentElement;
  const em = parseFloat(getComputedStyle(root).fontSize);
  const grip = document.createElement('div');
  grip.className = 'iop-grip';
  grip.tabIndex = 0;
  for (const [k, v] of Object.entries({role: 'separator', 'aria-orientation': 'vertical', 'aria-label': 'Width of the contents panel', 'aria-valuemin': MIN, 'aria-valuemax': MAX}))
    grip.setAttribute(k, v);
  let width = 17;
  const resize = value => {
    width = Math.min(MAX, Math.max(MIN, Number(value) || 17));
    root.style.setProperty('--iop-toc', `${width}rem`);
    grip.setAttribute('aria-valuenow', Math.round(width));
  };
  const keep = () => store.set('iop-toc-width', width.toFixed(1));
  resize(store.get('iop-toc-width') ?? 17);
  grip.addEventListener('pointerdown', e => { grip.setPointerCapture(e.pointerId); e.preventDefault(); });
  grip.addEventListener('pointermove', e => { if (grip.hasPointerCapture(e.pointerId)) resize(e.clientX / em); });
  grip.addEventListener('pointerup', keep);
  grip.addEventListener('dblclick', () => { resize(17); keep(); });
  grip.addEventListener('keydown', e => {
    if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
    resize(width + (e.key === 'ArrowRight' ? 1 : -1)); keep(); e.preventDefault();
  });
  toc.after(grip);
}

// Anchors that a later version renamed (publication/anchors/moved.yaml): an old link still finds its clause.
const moved = JSON.parse(document.getElementById('iop-moved')?.textContent || '{}');
const follow_moved = () => {
  const id = decodeURIComponent(location.hash.slice(1));
  if (id && !document.getElementById(id) && moved[id]) location.replace('#' + moved[id]);
};
addEventListener('hashchange', follow_moved);
follow_moved();

// Mermaid is a file next to the page (publication/template/vendor/), not a download from another server.
if (document.querySelector('.mermaid')) {
  await new Promise((done, failed) => {
    const script = Object.assign(document.createElement('script'), {src: 'MERMAID_URL', onload: done, onerror: failed});
    document.head.append(script);
  });
  const mermaid = window.mermaid;
  mermaid.initialize({startOnLoad: false});
  await mermaid.run();
  // The shared diagram styles stretch every diagram to the text width; keep the drawn size.
  for (const svg of document.querySelectorAll('.mermaid svg[viewBox]'))
    svg.style.setProperty('max-width', `min(100%, ${svg.viewBox.baseVal.width}px)`, 'important');
}
document.documentElement.dataset.ready = 'yes';
