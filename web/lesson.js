// A lesson page: one step at a time, and the Run buttons.
const { body } = document;
const $ = (q, el = document) => el.querySelector(q);
const $$ = (q, el = document) => [...el.querySelectorAll(q)];
const steps = $$('.step');
let at = 0;
let all = false;
let player = null;

const shown = () => steps.filter((s) => s.dataset.in === 'both' || s.dataset.in === body.dataset.mode);

function draw(scroll) {
  const list = shown();
  at = Math.max(0, Math.min(at, list.length - 1));
  for (const s of steps) s.classList.toggle('off', all ? !list.includes(s) : s !== list[at]);
  $('.where').textContent = all ? `${list.length} steps` : `Step ${at + 1} of ${list.length}`;
  $('.all').textContent = all ? 'One at a time' : 'Show all';
  for (const b of $$('.back')) b.disabled = all || at === 0;
  for (const b of $$('.next')) b.disabled = all || at === list.length - 1;
  $('.walk-end').hidden = all;
  for (const b of $$('.modes button')) b.setAttribute('aria-pressed', String(b.dataset.mode === body.dataset.mode));
  if (!scroll) return;
  history.replaceState(null, '', all ? location.pathname : `#step-${at + 1}`);
  const top = $('.walk');
  if (top.getBoundingClientRect().top < 0) top.scrollIntoView();
}

const go = (by) => { at += by; draw(true); };
for (const b of $$('.next')) b.addEventListener('click', () => go(1));
for (const b of $$('.back')) b.addEventListener('click', () => go(-1));
$('.all').addEventListener('click', () => { all = !all; draw(true); });
for (const b of $$('.modes button')) {
  b.addEventListener('click', () => {
    // Stay on the same step if it is in both, or else the nearest one before it.
    const now = steps.indexOf(shown()[at]);
    body.dataset.mode = b.dataset.mode;
    at = shown().filter((s) => steps.indexOf(s) <= now).length - 1;
    draw(true);
    if (b.dataset.mode === 'sim') start();
  });
}
const wanted = () => { const m = location.hash.match(/^#step-(\d+)$/); if (m) at = +m[1] - 1; };
addEventListener('hashchange', () => { wanted(); draw(false); });

for (const b of $$('.copy')) {
  b.addEventListener('click', async () => {
    await navigator.clipboard.writeText($('pre', b.parentNode).textContent);
    b.textContent = 'Copied';
    setTimeout(() => { b.textContent = 'Copy'; }, 1500);
  });
}

async function start() {
  if (player || !$('#pico')) return player;
  const { mount } = await import('./player/built/player.js');
  return (player ??= mount($('#pico'), JSON.parse($('#circuit').textContent)));
}

async function run(code, name, files) {
  // On a phone the Pico is below the step: bring it into view.
  const bench = $('.bench').getBoundingClientRect();
  if (bench.top > innerHeight * 0.6 || bench.bottom < innerHeight * 0.3) $('.bench').scrollIntoView({ behavior: 'smooth' });
  await (await start()).run(code, name, files);
}

for (const box of $$('.code')) {
  const text = $('textarea', box);
  const undo = $('.undo', box);
  text.addEventListener('input', () => { undo.hidden = text.value === text.defaultValue; });
  undo.addEventListener('click', () => { text.value = text.defaultValue; undo.hidden = true; });
  $('.run', box).addEventListener('click', () => run(text.value, box.dataset.name));
}
for (const form of $$('.say')) {
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    const words = $('input', form).value.replace(/[^\x20-\x7e]/g, '?');
    if (words.trim()) run($('.scroller', form.parentNode).textContent, 'scroller.py', { 'message.txt': words + '\n' });
  });
}

for (const el of $$('.walk, .modes')) el.hidden = false;
body.classList.add('js');
wanted();
draw(false);
if (body.dataset.mode === 'sim') start().catch((error) => { $('#pico').textContent = `The simulator could not load: ${error.message}`; });
