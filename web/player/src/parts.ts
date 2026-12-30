// The parts from the calendar's boxes, drawn in SVG and wired to the simulated
// Pico. Each part draws itself, says where its pins are, and turns what the
// Pico's pins do into light, sound or text (or the other way round).
//
// Part of the lesson player. AGPL-3.0-only, see ../LICENSE.
import { fontA00 } from '@wokwi/elements/dist/esm/lcd1602-font-a00';
import { VirtualPCF8574 } from 'velxio/simulation/I2CBusManager';
import { HD44780Decoder } from 'velxio/simulation/HD44780Decoder';
import type { Pico } from './pico';

export interface PartConfig { type: string; id: string; x: number; y: number; [key: string]: any }
/** Where a wire ends. `from` is the way it arrives: from the side, from below or from above. */
export interface PinPoint { x: number; y: number; from: 'side' | 'below' | 'above' }
export interface Part {
  pins: Record<string, PinPoint>;
  /** Called whenever a new chip is put on the board. */
  connect?(): void;
  /** Called on every frame that the screen draws. */
  frame?(now: number): void;
  /** Controls that need a normal form field, shown under the circuit. */
  controls?: HTMLElement[];
}

const NS = 'http://www.w3.org/2000/svg';
export function svg(name: string, attrs: Record<string, any> = {}, ...children: (Node | string)[]) {
  const el = document.createElementNS(NS, name) as SVGElement;
  for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, String(v));
  el.append(...children);
  return el;
}
export function html<K extends keyof HTMLElementTagNameMap>(name: K, attrs: Record<string, any> = {}, ...children: (Node | string)[]) {
  const el = document.createElement(name);
  for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, String(v));
  el.append(...children);
  return el;
}

/** How much of the time each pin was high since the last look: an LED's brightness. */
export class PinMeter {
  private high = false;
  private since = 0;
  private from = 0;
  private sum = 0;
  private rises = 0;
  constructor(private pico: Pico, private gpio: number) {
    pico.pins.onPinChange(gpio, (_pin: number, state: boolean) => {
      const now = this.now();
      if (this.high) this.sum += now - this.since;
      else if (state) this.rises++;
      this.high = state;
      this.since = now;
    });
  }
  private now() { return this.pico.sim.getCurrentNanos?.() ?? 0; }
  read() {
    const now = this.now();
    const span = now - this.from;
    if (span <= 0) {
      if (span < 0) { this.from = this.since = now; this.sum = this.rises = 0; }
      return { duty: this.high ? 1 : 0, hz: 0 };
    }
    const sum = this.sum + (this.high ? now - Math.max(this.since, this.from) : 0);
    const out = { duty: Math.max(0, Math.min(1, sum / span)), hz: (this.rises * 1e9) / span };
    this.from = this.since = now;
    this.sum = this.rises = 0;
    return out;
  }
}

/** A lamp: how light 0..1 looks to the eye is nearer to its square root. */
class Lamp {
  readonly el: SVGElement;
  private glow: SVGElement;
  private face: SVGElement;
  private last = '';
  constructor(shape: () => SVGElement, x: number, y: number, r: number) {
    this.glow = svg('circle', { cx: x, cy: y, r: r * 1.5, class: 'pp-glow', opacity: 0 });
    this.face = shape();
    this.face.setAttribute('opacity', '0');
    this.el = svg('g', {}, this.glow, this.face);
  }
  show(r: number, g: number, b: number) {
    const key = `${r},${g},${b}`;
    if (key === this.last) return;
    this.last = key;
    const top = Math.max(r, g, b);
    if (!top) { this.face.setAttribute('opacity', '0'); this.glow.setAttribute('opacity', '0'); return; }
    const c = [r, g, b].map((v) => Math.round(255 * Math.pow(v / top, 0.6)));
    const bright = Math.pow(top / 255, 0.4);
    this.face.setAttribute('fill', `rgb(${c})`);
    this.face.setAttribute('opacity', String(Math.min(1, 0.25 + bright * 0.85)));
    this.glow.setAttribute('fill', `rgb(${c})`);
    this.glow.setAttribute('opacity', String(bright * 0.7));
  }
}

type Build = (config: PartConfig, pico: Pico, g: SVGElement, side: 'left' | 'right') => Part;

const label = (x: number, y: number, text: string, extra: Record<string, any> = {}) =>
  svg('text', { x, y, class: 'pp-label', ...extra }, text);

/** A control that is pressed: with a mouse, a finger or the space bar. Shift-click keeps it down. */
function pressable(el: SVGElement, name: string, change: (down: boolean) => void) {
  el.setAttribute('tabindex', '0');
  el.setAttribute('role', 'button');
  el.setAttribute('aria-label', name);
  el.classList.add('pp-press');
  let held = false;
  const set = (down: boolean) => {
    el.classList.toggle('pp-down', down);
    el.setAttribute('aria-pressed', String(down));
    change(down);
  };
  el.addEventListener('pointerdown', (e) => {
    e.preventDefault();
    el.focus({ preventScroll: true });
    if (e.shiftKey || e.ctrlKey) { held = !held; set(held); return; }
    held = false;
    el.setPointerCapture(e.pointerId);
    set(true);
  });
  const up = () => { if (!held) set(false); };
  el.addEventListener('pointerup', up);
  el.addEventListener('pointercancel', up);
  el.addEventListener('contextmenu', (e) => e.preventDefault());
  el.addEventListener('keydown', (e) => {
    if (e.key !== ' ' && e.key !== 'Enter') return;
    e.preventDefault();
    if (!e.repeat) set(true);
  });
  el.addEventListener('keyup', (e) => { if (e.key === ' ' || e.key === 'Enter') up(); });
  el.addEventListener('blur', up);
}

function range(name: string, min: number, max: number, step: number, value: number, unit: string, change: (v: number) => void) {
  const input = html('input', { type: 'range', min, max, step, value });
  const out = html('output', {}, value + unit);
  input.addEventListener('input', () => { out.textContent = input.value + unit; change(+input.value); });
  return { input, row: html('label', { class: 'pp-field' }, html('span', {}, name), input, out) };
}

function neopixels(pico: Pico, gpio: number, order: string, lamps: Lamp[]) {
  // Each bit is one high pulse: about 0.4 us for a 0 and 0.8 us for a 1. A
  // quiet line for 50 us ends the message. `order` is what this part makes of
  // its three bytes: the ring takes green first, the strand blue.
  const at = [...order].map((c) => 'RGB'.indexOf(c));
  const colours = lamps.map(() => [0, 0, 0]);
  let dirty = true;
  let [rise, fall, bits, byte] = [0, 0, 0, 0];
  pico.pins.onPinChange(gpio, (_pin: number, high: boolean) => {
    const now = pico.sim.getCurrentNanos();
    if (high) {
      if (now - fall > 50_000) bits = 0;
      rise = now;
      return;
    }
    fall = now;
    byte = ((byte << 1) | (now - rise > 600 ? 1 : 0)) & 255;
    if (++bits % 8) return;
    const n = bits / 8 - 1;
    const led = colours[Math.floor(n / 3)];
    if (led) { led[at[n % 3]] = byte; dirty = true; }
  });
  return () => {
    if (!dirty) return;
    dirty = false;
    lamps.forEach((lamp, i) => lamp.show(colours[i][0], colours[i][1], colours[i][2]));
  };
}

const NAMED: Record<string, [number, number, number]> = { red: [255, 40, 30], green: [60, 220, 90] };

export const PARTS: Record<string, Build> = {
  /** The 15 mm red block LED, with its resistor in the anode's lead. */
  led(c, pico, g, side) {
    const [r, gr, b] = NAMED[c.colour ?? 'red'];
    const lx = side === 'left' ? 0 : 60;
    const square = () => svg('rect', { x: lx, y: 0, width: 50, height: 50, rx: 6 });
    const base = square();
    base.setAttribute('fill', '#7d2a26');
    const lamp = new Lamp(square, lx + 25, 25, 26);
    const end = side === 'left' ? 110 : 0;
    const near = side === 'left' ? 50 : 60;
    g.append(
      svg('path', { d: `M${near} 14H${end}M${near} 38H${end}`, class: 'pp-lead' }),
      svg('rect', { x: side === 'left' ? 64 : 10, y: 33, width: 34, height: 10, rx: 4, fill: '#d9c08a' }),
      ...[8, 14, 20].map((dx, i) => svg('rect', { x: (side === 'left' ? 64 : 10) + dx, y: 33, width: 3, height: 10, fill: ['#6b3f1d', '#1d1d1b', '#6b3f1d'][i] })),
      base, lamp.el, label(lx + 25, 64, c.label ?? 'LED', { 'text-anchor': 'middle' }));
    const meter = new PinMeter(pico, c.gpio);
    return {
      pins: { C: { x: end, y: 14, from: 'side' }, A: { x: end, y: 38, from: 'side' } },
      frame() { const d = meter.read().duty; lamp.show(r * d, gr * d, b * d); },
    };
  },

  button(c, pico, g, side) {
    const cap = svg('g', {},
      svg('rect', { width: 52, height: 52, rx: 5, fill: '#33332f' }),
      svg('circle', { cx: 26, cy: 26, r: 19, class: 'pp-cap', fill: c.colour === 'green' ? '#2e9d4a' : '#c8322a' }));
    g.append(cap, label(26, 66, c.label, { 'text-anchor': 'middle' }));
    let down = false;
    pressable(cap, `${c.label} button`, (d) => { down = d; pico.sim.setPinState(c.gpio, down); });
    const x = side === 'left' ? 52 : 0;
    return {
      pins: { V: { x, y: 12, from: 'side' }, P: { x, y: 40, from: 'side' } },
      connect() { pico.sim.setPinState(c.gpio, down); },
    };
  },

  /** Five LEDs in a box, segment 1 on the left, and the network resistor in front. */
  bar(c, pico, g) {
    g.append(svg('rect', { width: 170, height: 58, rx: 4, fill: '#24241f' }),
      svg('rect', { x: 6, y: 62, width: 158, height: 9, rx: 3, fill: '#d8a93a' }));
    const pins: Record<string, PinPoint> = { GND: { x: 170, y: 66, from: 'side' } };
    const lamps = c.gpios.map((gpio: number, i: number) => {
      const x = 10 + i * 31;
      const shape = () => svg('rect', { x, y: 8, width: 26, height: 42, rx: 2 });
      const base = shape();
      base.setAttribute('fill', '#5b2320');
      const lamp = new Lamp(shape, x + 13, 29, 15);
      g.append(base, lamp.el, svg('path', { d: `M${x + 13} 58V76`, class: 'pp-lead' }));
      pins[`S${i + 1}`] = { x: x + 13, y: 76, from: 'below' };
      return { lamp, meter: new PinMeter(pico, gpio) };
    });
    return { pins, frame() { for (const { lamp, meter } of lamps) { const d = meter.read().duty; lamp.show(255 * d, 40 * d, 30 * d); } } };
  },

  dip(c, pico, g) {
    g.append(svg('rect', { width: 170, height: 58, rx: 4, fill: '#b5302a' }), label(6, 12, 'ON', { class: 'pp-label pp-light' }));
    const on = c.gpios.map(() => false);
    const pins: Record<string, PinPoint> = { V: { x: 170, y: 6, from: 'side' } };
    c.gpios.forEach((gpio: number, i: number) => {
      const x = 10 + i * 31;
      const lever = svg('rect', { x: x + 6, y: 32, width: 14, height: 13, rx: 2, fill: '#fff' });
      const sw = svg('g', { tabindex: 0, role: 'switch', 'aria-checked': 'false', 'aria-label': `Switch ${i + 1}`, class: 'pp-press' },
        svg('rect', { x: x - 2, y: 2, width: 30, height: 55, fill: 'transparent' }),
        svg('rect', { x: x + 4, y: 15, width: 18, height: 32, rx: 2, fill: '#7c1d18' }), lever,
        label(x + 13, 56, String(i + 1), { 'text-anchor': 'middle', class: 'pp-label pp-light' }));
      const flip = () => {
        on[i] = !on[i];
        lever.setAttribute('y', on[i] ? '17' : '32');
        sw.setAttribute('aria-checked', String(on[i]));
        pico.sim.setPinState(gpio, on[i]);
      };
      sw.addEventListener('click', flip);
      sw.addEventListener('keydown', (e) => { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); flip(); } });
      g.append(sw, svg('path', { d: `M${x + 13} 58V66`, class: 'pp-lead' }));
      pins[`S${i + 1}`] = { x: x + 13, y: 66, from: 'below' };
    });
    return { pins, connect() { c.gpios.forEach((gpio: number, i: number) => pico.sim.setPinState(gpio, on[i])); } };
  },

  /** One 10 mm addressable RGB LED. */
  rgb(c, pico, g) {
    const shape = () => svg('circle', { cx: 28, cy: 28, r: 24 });
    const base = shape();
    base.setAttribute('class', 'pp-off');
    const lamp = new Lamp(shape, 28, 28, 24);
    g.append(svg('path', { d: 'M40 12H84M50 28H84M40 44H84', class: 'pp-lead' }), base, lamp.el, label(28, 66, c.label, { 'text-anchor': 'middle' }));
    return {
      pins: { V: { x: 84, y: 12, from: 'side' }, GND: { x: 84, y: 28, from: 'side' }, DIN: { x: 84, y: 44, from: 'side' } },
      frame: neopixels(pico, c.gpio, c.order ?? 'RGB', [lamp]),
    };
  },

  /** The 12-LED ring. LED 6 is at the top, as it sits in the breadboard. */
  ring(c, pico, g) {
    const n = c.count ?? 12;
    g.append(svg('circle', { cx: 80, cy: 80, r: 62, fill: 'none', stroke: '#2b2b27', 'stroke-width': 32 }),
      svg('rect', { x: 140, y: 56, width: 32, height: 48, rx: 3, fill: '#2b2b27' }));
    const lamps = Array.from({ length: n }, (_, i) => {
      const a = Math.PI / 2 + (i / n) * 2 * Math.PI;
      const [x, y] = [80 + 62 * Math.cos(a), 80 + 62 * Math.sin(a)];
      const shape = () => svg('circle', { cx: x, cy: y, r: 10 });
      const base = shape();
      base.setAttribute('class', 'pp-off');
      const lamp = new Lamp(shape, x, y, 10);
      g.append(base, lamp.el, label(80 + 38 * Math.cos(a), 83.5 + 38 * Math.sin(a), String(i), { 'text-anchor': 'middle' }));
      return lamp;
    });
    return {
      pins: { GND: { x: 172, y: 66, from: 'side' }, DIN: { x: 172, y: 80, from: 'side' }, V: { x: 172, y: 94, from: 'side' } },
      frame: neopixels(pico, c.gpio, c.order ?? 'GRB', lamps),
    };
  },

  /** The 15 fairy lights, hung along the top. */
  strand(c, pico, g) {
    const n = c.count ?? 15;
    const width = c.width ?? 660;
    const gap = (width - 40) / (n - 1);
    const sag = (i: number) => 14 + 16 * Math.sin((i / (n - 1)) * Math.PI * 3) ** 2;
    let d = `M0 46V30Q4 14 20 ${sag(0)}`;
    for (let i = 1; i < n; i++) d += `L${20 + i * gap} ${sag(i)}`;
    g.append(svg('path', { d, fill: 'none', stroke: '#8a8a80', 'stroke-width': 2.5, 'stroke-linejoin': 'round' }),
      svg('path', { d: 'M0 46h28M14 46V38Q14 30 4 26M28 46V40Q26 30 4 26', class: 'pp-lead', fill: 'none' }));
    const lamps = Array.from({ length: n }, (_, i) => {
      const [x, y] = [20 + i * gap, sag(i)];
      const shape = () => svg('circle', { cx: x, cy: y, r: 11 });
      const base = shape();
      base.setAttribute('class', 'pp-off');
      const lamp = new Lamp(shape, x, y, 11);
      g.append(base, lamp.el);
      return lamp;
    });
    return {
      pins: { V: { x: 0, y: 46, from: 'below' }, DIN: { x: 14, y: 46, from: 'below' }, GND: { x: 28, y: 46, from: 'below' } },
      frame: neopixels(pico, c.gpio, c.order ?? 'BGR', lamps),
    };
  },

  /** The slide potentiometer, on an ADC pin (GP26 to GP28). */
  slider(c, pico, g) {
    const channel = c.gpio - 26;
    let value = c.value ?? 50;
    const knob = svg('g', { class: 'pp-press' },
      svg('rect', { x: -9, y: 8, width: 18, height: 38, rx: 3, fill: '#e9e6dc', stroke: '#55554e' }), svg('path', { d: 'M0 12V42', stroke: '#b3261e', 'stroke-width': 2 }));
    g.append(svg('rect', { width: 220, height: 54, rx: 4, fill: '#3a3a35' }), svg('rect', { x: 22, y: 24, width: 176, height: 6, rx: 3, fill: '#111' }), knob, label(110, 68, 'Slider', { 'text-anchor': 'middle' }));
    const put = () => {
      knob.setAttribute('transform', `translate(${22 + value * 1.76} 0)`);
      pico.sim.setADCValue(channel, Math.round(value * 40.95));
    };
    const field = range('Slider', 0, 100, 1, value, '%', (v) => { value = v; put(); });
    let drag = false;
    knob.addEventListener('pointerdown', (e) => { drag = true; knob.setPointerCapture(e.pointerId); e.preventDefault(); });
    knob.addEventListener('pointermove', (e) => {
      if (!drag) return;
      const m = (g as SVGGraphicsElement).getScreenCTM()!;
      field.input.value = String((((e.clientX - m.e) / m.a) - 22) / 1.76);
      field.input.dispatchEvent(new Event('input'));
    });
    for (const end of ['pointerup', 'pointercancel']) knob.addEventListener(end, () => { drag = false; });
    knob.setAttribute('transform', `translate(${22 + value * 1.76} 0)`);
    return {
      pins: { V: { x: 0, y: 10, from: 'side' }, OUT: { x: 0, y: 27, from: 'side' }, GND: { x: 0, y: 44, from: 'side' } },
      connect: put, controls: [field.row],
    };
  },

  /** The 1x4 membrane keypad. Its ribbon goes to the breadboard at the top here. */
  keypad(c, pico, g) {
    g.append(svg('rect', { y: 16, width: 200, height: 66, rx: 6, fill: '#22303c' }),
      svg('rect', { x: 20, y: 0, width: 160, height: 18, fill: '#d8d5ca' }));
    const down = c.gpios.map(() => false);
    c.gpios.forEach((gpio: number, i: number) => {
      const key = svg('g', {}, svg('rect', { x: 8 + i * 47, y: 26, width: 43, height: 46, rx: 5, class: 'pp-cap', fill: '#3f7fae' }),
        svg('text', { x: 29.5 + i * 47, y: 57, 'text-anchor': 'middle', class: 'pp-key' }, String(i + 1)));
      pressable(key, `Key ${i + 1}`, (d) => { down[i] = d; pico.sim.setPinState(gpio, d); });
      g.append(key);
    });
    const pins: Record<string, PinPoint> = {};
    for (let i = 0; i < 5; i++) pins[`P${i + 1}`] = { x: 36 + i * 32, y: 0, from: 'above' };
    return { pins, connect() { c.gpios.forEach((gpio: number, i: number) => pico.sim.setPinState(gpio, down[i])); } };
  },

  /** The DHT20 temperature and humidity sensor, at I2C address 0x38. */
  dht20(c, pico, g) {
    let [t, rh] = [21.5, 45];
    const text = label(33, 74, '', { 'text-anchor': 'middle' });
    const show = () => { text.textContent = `${t.toFixed(1)}°C  ${rh}%`; };
    g.append(svg('rect', { width: 66, height: 62, rx: 4, fill: '#f3f1ea', stroke: '#8a8a80' }),
      ...[0, 1, 2, 3].flatMap((r) => [0, 1, 2, 3].map((k) => svg('rect', { x: 8 + k * 13, y: 8 + r * 12, width: 9, height: 8, fill: '#8a8a80' }))), text);
    show();
    const temp = range('Temperature', 5, 40, 0.5, t, '°C', (v) => { t = v; show(); });
    const hum = range('Humidity', 0, 100, 1, rh, '%', (v) => { rh = v; show(); });
    let at = 0;
    let data: number[] = [];
    i2cBus(pico).set(0x38, {
      write: () => true,
      read() {
        if (!at) {
          // Datasheet: status, 20 bits of humidity, 20 bits of temperature, then a CRC.
          const h = Math.min(0xfffff, Math.round((rh / 100) * 0x100000));
          const n = Math.round(((t + 50) / 200) * 0x100000);
          data = [0x18, (h >> 12) & 255, (h >> 4) & 255, ((h & 15) << 4) | ((n >> 16) & 15), (n >> 8) & 255, n & 255];
          let crc = 0xff;
          for (const byte of data) { crc ^= byte; for (let k = 0; k < 8; k++) crc = crc & 128 ? ((crc << 1) ^ 0x31) & 255 : (crc << 1) & 255; }
          data.push(crc);
        }
        return data[at++] ?? 0xff;
      },
      stop() { at = 0; },
    });
    const y = (i: number) => 10 + i * 14;
    return {
      pins: { V: { x: 66, y: y(0), from: 'side' }, SDA: { x: 66, y: y(1), from: 'side' }, GND: { x: 66, y: y(2), from: 'side' }, SCL: { x: 66, y: y(3), from: 'side' } },
      controls: [temp.row, hum.row],
    };
  },

  /** The 16x2 LCD on its I2C backpack, at address 0x27. */
  lcd(_c, pico, g) {
    const glass = svg('rect', { x: 14, y: 18, width: 204, height: 58, rx: 3, class: 'pp-glass' });
    g.append(svg('rect', { width: 232, height: 94, rx: 5, fill: '#1f5f3a' }), glass);
    const cells = Array.from({ length: 32 }, (_, i) => {
      const cell = svg('path', { transform: `translate(${20 + (i % 16) * 12.1} ${25 + (i >> 4) * 24})`, class: 'pp-dots' });
      g.append(cell);
      return cell;
    });
    const cursor = svg('rect', { width: 10, height: 2, class: 'pp-dots', opacity: 0 });
    g.append(cursor);
    const words = svg('title', {}, 'LCD, blank');
    g.append(words);
    let chars: number[] = Array(32).fill(32);
    let cgram: ArrayLike<number> = new Uint8Array(64);
    let snap: any = null;
    let dirty = true;
    const decoder: any = new HD44780Decoder({ cols: 16, rows: 2 });
    decoder.onCharsChange = (list: ArrayLike<number>) => { chars = Array.from(list); dirty = true; };
    decoder.onCgramChange = (list: ArrayLike<number>) => { cgram = Uint8Array.from(list); dirty = true; };
    decoder.onCursorChange = (s: any) => { snap = { ...s }; dirty = true; };
    decoder.onBacklightChange = (on: boolean) => glass.classList.toggle('pp-lit', on);
    const pcf: any = new VirtualPCF8574(0x27);
    pcf.onWrite = (v: number) => decoder.feedPCF8574Byte(v);
    i2cBus(pico).set(0x27, { write: (b) => pcf.writeByte(b) !== false, read: () => pcf.readByte() & 255, stop: () => pcf.stop?.() });
    const glyph = (code: number) => {
      let d = '';
      for (let row = 0; row < 8; row++) {
        const bits = code < 16 ? cgram[(code & 7) * 8 + row] : fontA00[code * 8 + row];
        for (let col = 0; col < 5; col++) if (bits & (code < 16 ? 16 >> col : 1 << col)) d += `M${col * 2} ${row * 2.4}h1.8v2.2h-1.8z`;
      }
      return d;
    };
    return {
      pins: { GND: { x: 0, y: 14, from: 'side' }, V: { x: 0, y: 32, from: 'side' }, SDA: { x: 0, y: 60, from: 'side' }, SCL: { x: 0, y: 78, from: 'side' } },
      frame(now) {
        const blink = snap?.cursorOn && (!snap.cursorBlink || now % 1000 < 500);
        cursor.setAttribute('opacity', blink ? '1' : '0');
        if (!dirty) return;
        dirty = false;
        chars.forEach((code, i) => cells[i].setAttribute('d', glyph(code)));
        if (snap) { cursor.setAttribute('x', String(20 + snap.cursorCol * 12.1)); cursor.setAttribute('y', String(44 + snap.cursorRow * 24)); }
        const text = String.fromCharCode(...chars.map((x) => (x < 16 ? 0x25a0 : x)));
        words.textContent = `LCD: ${text.slice(0, 16).trim()} / ${text.slice(16).trim()}`;
        g.dataset.text = text;
      },
    };
  },

  /** A passive piezo buzzer: not in the calendar, for one of Day 7's extras. */
  buzzer(c, pico, g) {
    const wave = svg('path', { d: 'M62 14q8 12 0 24M70 8q12 18 0 36', fill: 'none', stroke: '#b3261e', 'stroke-width': 2, opacity: 0 });
    g.append(svg('circle', { cx: 30, cy: 26, r: 24, fill: '#24241f' }), svg('circle', { cx: 30, cy: 26, r: 4, fill: '#000', stroke: '#77776f' }), wave, label(30, 64, 'Buzzer (extra part)', { 'text-anchor': 'middle' }));
    const meter = new PinMeter(pico, c.gpio);
    let audio: AudioContext | null = null;
    let tone: OscillatorNode | null = null;
    let gain: GainNode | null = null;
    const box = html('input', { type: 'checkbox' });
    box.addEventListener('change', () => { if (box.checked) audio ??= new AudioContext(); void audio?.resume(); });
    return {
      pins: { P: { x: 6, y: 16, from: 'side' }, GND: { x: 6, y: 36, from: 'side' } },
      controls: [html('label', { class: 'pp-field' }, html('span', {}, 'Buzzer sound'), box)],
      frame() {
        const { duty, hz } = meter.read();
        const on = duty > 0 && duty < 1 && hz > 20;
        wave.setAttribute('opacity', on ? '1' : '0');
        if (audio && !tone) {
          tone = audio.createOscillator(); gain = audio.createGain();
          tone.type = 'square'; gain.gain.value = 0;
          tone.connect(gain).connect(audio.destination); tone.start();
        }
        if (!audio || !tone || !gain) return;
        if (on) tone.frequency.setTargetAtTime(hz, audio.currentTime, 0.01);
        gain.gain.setTargetAtTime(on && box.checked ? 0.04 : 0, audio.currentTime, 0.01);
      },
    };
  },

  /** A Flipper Zero that sends the same lines down the wire as Day 13's say.js and lights.js. */
  flipper(c, pico, g) {
    const screen = svg('text', { x: 14, y: 26, class: 'pp-flip' }, 'Ready');
    g.append(svg('rect', { width: 120, height: 56, rx: 14, fill: '#f5f3ec', stroke: '#8a8a80' }),
      svg('rect', { x: 9, y: 9, width: 66, height: 34, rx: 4, fill: '#ff8a1f' }), screen,
      svg('circle', { cx: 97, cy: 27, r: 14, fill: '#fff', stroke: '#8a8a80' }), svg('circle', { cx: 97, cy: 27, r: 5, fill: '#ff8a1f' }),
      label(60, 70, 'Flipper Zero', { 'text-anchor': 'middle' }));
    let heard = '';
    let timer = 0;
    const show = (text: string) => { screen.textContent = text; };
    pico.onUart0 = (char) => {
      heard = (heard + char).slice(-40);
      if (!/(SAID|LIT)\r?\n/.test(heard)) return;
      clearTimeout(timer);
      show(heard.includes('SAID') ? 'Sent!' : 'Lights set');
      heard = '';
    };
    const send = (line: string) => {
      heard = '';
      show('Sending');
      clearTimeout(timer);
      timer = window.setTimeout(() => show('No answer'), 4000);
      pico.uart0('\n' + line + '\n');
    };
    const text = html('input', { type: 'text', value: 'Hello from the Flipper /smile', maxlength: 200 });
    const say = html('form', { class: 'pp-field' }, html('span', {}, 'say'), text, html('button', { class: 'pp-button' }, 'Send'));
    say.addEventListener('submit', (e) => { e.preventDefault(); send('SAY ' + text.value.replace(/[^\x20-\x7e]/g, '?')); });
    const pick = html('select', { 'aria-label': 'Lights' }, ...c.lights.map(([name, word]: string[]) => html('option', { value: word }, name)));
    const lights = html('form', { class: 'pp-field' }, html('span', {}, 'lights'), pick, html('button', { class: 'pp-button' }, 'Send'));
    lights.addEventListener('submit', (e) => { e.preventDefault(); send('LIGHTS ' + pick.value); });
    text.setAttribute('aria-label', 'Message for the Pico');
    return {
      pins: { V: { x: 120, y: 10, from: 'side' }, GND: { x: 120, y: 22, from: 'side' }, TX: { x: 120, y: 34, from: 'side' }, RX: { x: 120, y: 46, from: 'side' } },
      controls: [say, lights],
    };
  },

  /** No part at all: the thermometer inside the Pico's own chip. */
  chip(_c, pico) {
    let t = 27;
    const put = () => pico.sim.setADCValue(4, Math.round(((0.706 - (t - 27) * 0.001721) / 3.3) * 4095));
    const field = range('Chip temperature', 10, 50, 1, t, '°C', (v) => { t = v; put(); });
    return { pins: {}, connect: put, controls: [field.row] };
  },
};

interface Device { write(byte: number): boolean; read(): number; stop(): void }
const buses = new WeakMap<Pico, Map<number, Device>>();
/** What is on the Pico's second I2C bus (I2C1), by address. */
export function i2cBus(pico: Pico) {
  let bus = buses.get(pico);
  if (!bus) buses.set(pico, (bus = new Map()));
  return bus;
}
const [SDA, SCL] = [14, 15];
export function connectI2c(pico: Pico) {
  const bus = i2cBus(pico);
  if (!bus.size) return;
  let now: Device | undefined;
  pico.sim.i2cBuses[1].setTransactionHandler({
    start: (address: number) => !!(now = bus.get(address)),
    write: (byte: number) => now?.write(byte) ?? false,
    read: () => now?.read() ?? 0xff,
    stop: () => { now?.stop(); now = undefined; },
  });
}

/**
 * i2c.scan() asks each address with no data. The Pico's I2C hardware cannot
 * send that, so MicroPython works the two pins by hand, and this answers it by
 * hand: read eight bits, then hold SDA low for the ninth if the address is here.
 */
export function answerScans(pico: Pico) {
  const bus = i2cBus(pico);
  if (!bus.size) return;
  const line = { [SDA]: true, [SCL]: true };
  let [bits, byte] = [-1, 0];
  const hold = (low: boolean) => pico.sim.busDriveInput(SDA, !low);
  const moved = (pin: number, high: boolean) => {
    if (line[pin] === high) return;
    line[pin] = high;
    if (pin === SDA) {
      if (line[SCL]) [bits, byte] = high ? [-1, 0] : [0, 0]; // stop, or start
      return;
    }
    if (bits < 0) return;
    if (high) {
      if (bits < 8) { byte = (byte << 1) | (line[SDA] ? 1 : 0); bits++; }
    } else if (bits === 8) {
      bits = 9;
      if (bus.has(byte >> 1)) hold(true);
    } else if (bits === 9) {
      bits = -1;
      hold(false);
    }
  };
  for (const pin of [SDA, SCL]) pico.pins.onPadChange(pin, (e) => moved(pin, e.drive !== 'low'));
}
