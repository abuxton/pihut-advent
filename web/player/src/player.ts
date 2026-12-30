// The lesson player: a Pico, the parts wired to it, and its serial console.
//
//   import { mount } from './player.js';
//   const player = mount(element, { parts: [...], wires: [...] });
//   await player.run('print("hello")');
//
// Part of the lesson player. AGPL-3.0-only, see ../LICENSE.
import { registerFirmwareVariant } from 'velxio/simulation/MicroPythonLoader';
import { Pico, type FileMap } from './pico';
import { PARTS, PinMeter, answerScans, connectI2c, html, svg, type Part, type PartConfig, type PinPoint } from './parts';

export interface PlayerConfig {
  parts?: PartConfig[];
  /** [the Pico's physical pin 1 to 40, "part.PIN"], as you would wire it on the desk. */
  wires?: [number, string][];
  /** Files that are on the Pico from the start: name and text. */
  files?: FileMap;
  /** The same, but fetched: name and address, with any [old, new] changes to make to the text. */
  fetch?: Record<string, string | { url: string; replace: [string, string][] }>;
  /** Set the Pico's clock to the computer's before each run, as `mpremote rtc --set` does. */
  clock?: boolean;
}

// The firmware is served with this file. micropython.org is not asked.
registerFirmwareVariant('pico', {
  cacheKey: 'pico-player-micropython-1.20.0',
  remoteUrl: new URL('./micropython-rp2040.uf2', import.meta.url).href,
  fallbackPath: new URL('./micropython-rp2040.uf2', import.meta.url).href,
  fsFlashStart: 0xa0000,
  fsBlockCount: 352,
});

const LEFT = ['GP0', 'GP1', 'GND', 'GP2', 'GP3', 'GP4', 'GP5', 'GND', 'GP6', 'GP7', 'GP8', 'GP9', 'GND', 'GP10', 'GP11', 'GP12', 'GP13', 'GND', 'GP14', 'GP15'];
const RIGHT = ['VBUS', 'VSYS', 'GND', 'EN', '3V3', 'VREF', 'GP28', 'GND', 'GP27', 'GP26', 'RUN', 'GP22', 'GND', 'GP21', 'GP20', 'GP19', 'GP18', 'GND', 'GP17', 'GP16'];
const PICO = { x: 292, y: 0, w: 116, h: 356 };
const SIGNALS = ['#2f6fb0', '#2e8b57', '#8a55b5', '#b5791f', '#1f8f95', '#b04a86', '#5d7d1f'];

const pinName = (n: number) => (n <= 20 ? LEFT[n - 1] : RIGHT[40 - n]);
const pinPoint = (n: number) => ({ left: n <= 20, x: n <= 20 ? PICO.x : PICO.x + PICO.w, y: PICO.y + 17 + (n <= 20 ? n - 1 : 40 - n) * 17 });

function drawPico(pico: Pico, used: Set<number>) {
  const { x, y, w, h } = PICO;
  const g = svg('g', { transform: `translate(${x} ${y})` },
    svg('rect', { width: w, height: h, rx: 6, fill: '#1d7a4c' }),
    svg('rect', { x: w / 2 - 17, y: -10, width: 34, height: 26, rx: 2, fill: '#c9c9c4', stroke: '#8a8a80' }),
    svg('rect', { x: w / 2 - 17, y: 150, width: 34, height: 34, rx: 2, fill: '#24241f' }),
    svg('text', { x: w / 2, y: 170, 'text-anchor': 'middle', class: 'pp-chip' }, 'RP2040'));
  for (let n = 1; n <= 40; n++) {
    const p = pinPoint(n);
    const [px, py] = [p.x - x, p.y - y];
    g.append(svg('circle', { cx: p.left ? px + 5 : px - 5, cy: py, r: 4.5, fill: used.has(n) ? '#ffd24a' : '#c7a64a' }),
      svg('text', { x: p.left ? 13 : w - 13, y: py + 3, 'text-anchor': p.left ? 'start' : 'end', class: used.has(n) ? 'pp-pin pp-used' : 'pp-pin' }, pinName(n)));
  }
  const led = svg('rect', { x: 43, y: 24, width: 10, height: 6, rx: 1, class: 'pp-off' });
  const lit = svg('g', { opacity: 0, 'pointer-events': 'none' }, svg('circle', { cx: 48, cy: 27, r: 11, class: 'pp-glow', fill: '#5dff7a' }), svg('rect', { x: 43, y: 24, width: 10, height: 6, rx: 1, fill: '#7dff93' }));
  const boot = svg('g', { tabindex: 0, role: 'button', 'aria-label': 'BOOTSEL button', class: 'pp-press' },
    svg('rect', { x: 40, y: 48, width: 36, height: 34, fill: 'transparent' }),
    svg('rect', { x: 46, y: 50, width: 24, height: 17, rx: 3, fill: '#d6d6d0' }), svg('circle', { cx: 58, cy: 58.5, r: 6, class: 'pp-cap', fill: '#fff', stroke: '#8a8a80' }),
    svg('text', { x: 58, y: 77, 'text-anchor': 'middle', class: 'pp-pin' }, 'BOOTSEL'));
  const press = (down: boolean) => { boot.classList.toggle('pp-down', down); pico.bootsel(down); };
  boot.addEventListener('pointerdown', (e) => { e.preventDefault(); boot.setPointerCapture(e.pointerId); press(true); });
  for (const end of ['pointerup', 'pointercancel', 'blur', 'keyup']) boot.addEventListener(end, () => press(false));
  boot.addEventListener('keydown', (e) => { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); press(true); } });
  g.append(led, lit, boot);
  const meter = new PinMeter(pico, 25);
  return { g, frame: () => lit.setAttribute('opacity', String(Math.pow(meter.read().duty, 0.45))) };
}

/** Lay the wires in lanes either side of the Pico, so that none hides another. */
function drawWires(wires: { pin: number; to: PinPoint; ax: number; ay: number }[], low: number) {
  const lanes = { left: 0, right: 0, over: 0, under: 0 };
  let colour = 0;
  const g = svg('g', { class: 'pp-wires' });
  const turns: Record<string, number> = {};
  for (const { pin, to, ax, ay } of wires) {
    const from = pinPoint(pin);
    const name = pinName(pin);
    const stroke = name === 'GND' ? '#2b2b27' : name === 'VBUS' ? '#c8322a' : name === '3V3' ? '#e07b1a' : SIGNALS[colour++ % SIGNALS.length];
    const [tx, ty] = [ax + to.x, ay + to.y];
    const goesLeft = tx < PICO.x + PICO.w / 2;
    const laneX = (left: boolean) => (left ? PICO.x - 12 - 6 * lanes.left++ : PICO.x + PICO.w + 12 + 6 * lanes.right++);
    const points: [number, number][] = [[from.x, from.y]];
    const first = laneX(from.left);
    points.push([first, from.y]);
    let x = first;
    if (from.left !== goesLeft) {
      // To the other side: over the top of the Pico, or underneath from its lower pins.
      const y = from.y < PICO.h / 2 ? -18 - 6 * lanes.over++ : low + 8 + 6 * lanes.under++;
      x = laneX(goesLeft);
      points.push([first, y], [x, y]);
    }
    if (to.from === 'side') points.push([x, ty], [tx, ty]);
    else {
      const key = `${to.from}${ax},${ay}`;
      const n = (turns[key] = (turns[key] ?? 0) + 1);
      const y = to.from === 'below' ? ty + 2 + 6 * n : ty - 2 - 6 * n;
      points.push([x, y], [tx, y], [tx, ty]);
    }
    const d = 'M' + points.map((p) => p.join(' ')).join('L');
    g.append(svg('path', { d, class: 'pp-wire-edge' }), svg('path', { d, stroke }, svg('title', {}, `Pin ${pin} (${name})`)));
  }
  return g;
}

export function mount(root: HTMLElement, config: PlayerConfig = {}) {
  const pico = new Pico();
  const layer = svg('g');
  const parts = new Map<string, { part: Part; config: PartConfig }>();
  for (const c of config.parts ?? []) {
    const g = svg('g', { transform: `translate(${c.x ?? 0} ${c.y ?? 0})`, 'data-part': c.id });
    layer.append(g);
    parts.set(c.id, { config: c, part: PARTS[c.type](c, pico, g, (c.x ?? 0) < PICO.x ? 'left' : 'right') });
  }
  const wires = (config.wires ?? []).map(([pin, end]) => {
    const [id, name] = end.split('.');
    const { part, config: c } = parts.get(id)!;
    return { pin, to: part.pins[name], ax: c.x, ay: c.y };
  });
  answerScans(pico);
  const board = drawPico(pico, new Set(wires.map((w) => w.pin)));
  const scene = svg('svg', { class: 'pp-scene', role: 'group', 'aria-label': 'The Pico and its circuit' },
    board.g, drawWires(wires, PICO.h), layer);

  const status = html('span', { class: 'pp-status', role: 'status' });
  const stop = html('button', { type: 'button', class: 'pp-button pp-stop', disabled: '' }, 'Stop');
  const reset = html('button', { type: 'button', class: 'pp-button' }, 'Reset');
  const out = html('pre', { class: 'pp-console', tabindex: 0, 'aria-label': 'What the Pico prints' });
  const line = html('input', { type: 'text', 'aria-label': 'Type to the Pico', placeholder: 'Type Python here, then Enter', autocapitalize: 'off', autocomplete: 'off', spellcheck: 'false' });
  const form = html('form', { class: 'pp-type' }, html('span', { 'aria-hidden': 'true' }, '>>>'), line);
  const controls = html('div', { class: 'pp-controls' });
  for (const { part } of parts.values()) controls.append(...(part.controls ?? []));
  if ((config.parts ?? []).some((p) => p.type === 'button' || p.type === 'keypad')) {
    controls.append(html('p', { class: 'pp-hint' }, 'To hold one down while you press another, Shift-click it.'));
  }
  root.classList.add('pp');
  root.replaceChildren(html('div', { class: 'pp-bar' }, status, stop, reset), scene, controls, out, form);

  let text = '';
  let drawn = '';
  const decoder = new TextDecoder();
  const fromPico = (bytes: string) => print(decoder.decode(Uint8Array.from(bytes, (c) => c.charCodeAt(0)), { stream: true }));
  const print = (more: string) => {
    for (const ch of more) {
      if (ch === '\b') text = text.slice(0, -1);
      else if (ch !== '\r') text += ch;
    }
    if (text.includes('\x1b')) text = text.replace(/\x1b\[\d*[A-Z]/g, '');
    if (text.length > 20000) text = text.slice(-15000);
  };
  const fresh = () => { if (text && !text.endsWith('\n')) text += '\n'; };

  pico.onOutput = fromPico;
  const words = { off: 'Off', booting: 'Starting the Pico…', ready: 'Ready', running: 'Running' };
  pico.onState = (state) => {
    status.textContent = state === 'running' && label ? `Running ${label}` : words[state];
    root.dataset.state = state;
    stop.disabled = state !== 'running';
    root.dispatchEvent(new CustomEvent('pico-state', { detail: state }));
  };
  pico.onChip = () => {
    connectI2c(pico);
    for (const { part } of parts.values()) part.connect?.();
  };

  let label = '';
  let files: Promise<FileMap> | null = null;
  const loadFiles = () => (files ??= (async () => {
    const got: FileMap = { ...config.files };
    for (const [name, from] of Object.entries(config.fetch ?? {})) {
      const { url, replace } = typeof from === 'string' ? { url: from, replace: [] } : from;
      const answer = await fetch(url);
      if (!answer.ok) throw new Error(`${name}: ${answer.status}`);
      got[name] = replace.reduce((text, [a, b]) => text.replaceAll(a, b), await answer.text());
    }
    return got;
  })());
  let booted: Promise<boolean> | null = null;
  const boot = () => (booted ??= loadFiles().then((f) => pico.boot(f)).catch((error) => {
    booted = null; files = null;
    status.textContent = 'The Pico did not start';
    fresh();
    print(`Could not load the simulator (${error.message}). Check your connection, then press Reset.\n`);
    return false;
  }));

  async function run(code: string, name = '', extra: FileMap = {}) {
    if (!(await boot())) return false;
    label = name;
    fresh();
    text = '';
    root.dataset.state = 'running';
    let before = '';
    if (config.clock) {
      const d = new Date();
      before += `import machine\nmachine.RTC().datetime((${d.getFullYear()},${d.getMonth() + 1},${d.getDate()},${(d.getDay() + 6) % 7},${d.getHours()},${d.getMinutes()},${d.getSeconds()},0))\n`;
    }
    for (const [file, body] of Object.entries(extra)) before += `f=open(${JSON.stringify(file)},'w')\nf.write(${JSON.stringify(body)})\nf.close()\n`;
    if (before && !(await pico.run(before))) return false;
    return pico.run(code);
  }

  stop.addEventListener('click', () => pico.interrupt());
  reset.addEventListener('click', () => { text = ''; booted = null; void boot(); });
  form.addEventListener('submit', (e) => { e.preventDefault(); pico.type(line.value + '\r'); line.value = ''; });
  form.addEventListener('keydown', (e) => { if (e.ctrlKey && e.key === 'c' && line.selectionStart === line.selectionEnd) pico.interrupt(); });

  const frame = (now: number) => {
    if (!root.isConnected && now > 5000) { pico.sim.stop(); return; }
    board.frame();
    for (const { part } of parts.values()) part.frame?.(now);
    if (text !== drawn) {
      const end = out.scrollHeight - out.scrollTop - out.clientHeight < 30;
      out.textContent = drawn = text;
      if (end) out.scrollTop = out.scrollHeight;
    }
    requestAnimationFrame(frame);
  };
  // Just big enough for what is on the desk.
  const fit = () => {
    const box = scene.getBBox?.() as DOMRect | undefined;
    const top = Math.min(-14, ...(config.parts ?? []).map((p) => (p.y ?? 0) - 12), -24 - 6 * wires.filter((w) => w.pin > 30).length);
    const bottom = Math.max(PICO.h + 34, box && box.height ? box.y + box.height + 6 : 0);
    const alone = !wires.length;
    scene.setAttribute('viewBox', alone ? `${PICO.x - 150} ${top} ${PICO.w + 300} ${PICO.h - top + 10}` : `0 ${top} 700 ${bottom - top}`);
  };
  pico.onState('off');
  fit();
  requestAnimationFrame(fit);
  requestAnimationFrame(frame);
  void boot();
  return { run, stop: () => pico.interrupt(), boot, pico, get output() { return text; } };
}
