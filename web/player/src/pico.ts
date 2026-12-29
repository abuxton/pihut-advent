// A Raspberry Pi Pico running real MicroPython in the page.
//
// Velxio's RP2040 simulator does the hard part (the chip, the firmware, the
// Pico's little filesystem, USB). This file talks to it the way mpremote
// talks to a real Pico: over the USB serial port, in MicroPython's raw REPL.
// So a script runs here just as `mpremote run` would run it.
//
// Part of the lesson player. AGPL-3.0-only, see ../LICENSE.
import { RP2040Simulator } from 'velxio/simulation/RP2040Simulator';
import { PinManager } from 'velxio/simulation/PinManager';

export type FileMap = Record<string, string>;
type State = 'off' | 'booting' | 'ready' | 'running';

const CTRL_A = '\x01';
const CTRL_B = '\x02';
const CTRL_C = '\x03';
const CTRL_D = '\x04';

export class Pico {
  readonly pins = new PinManager();
  readonly sim = new RP2040Simulator(this.pins) as any;
  state: State = 'off';

  /** What the Pico prints, a byte at a time: UTF-8. */
  onOutput: (text: string) => void = () => {};
  onState: (state: State) => void = () => {};
  /** Called for each new chip, so the parts can put their levels back on it. */
  onChip: () => void = () => {};
  /** What the Pico sends on UART0, its GP0. */
  onUart0: (char: string) => void = () => {};

  private raw = '';
  private mode: 'boot' | 'raw' | 'sent' | 'banner' | 'output' | 'error' | 'repl' = 'boot';
  private wake: (() => void) | null = null;
  private turn = 0;

  constructor() {
    this.sim.onSerialData = (char: string, uart?: number) => {
      if (uart === undefined) this.receive(char);
    };
  }

  private setState(state: State) {
    this.state = state;
    this.onState(state);
  }

  private receive(char: string) {
    // Leaving the raw REPL prints MicroPython's banner: only its prompt is wanted.
    if (this.mode === 'banner') {
      this.raw += char;
      if (!this.raw.endsWith('>>> ')) return;
      this.mode = 'repl';
      char = '>>> ';
    }
    if (this.mode === 'repl') return this.onOutput(char);
    if (this.mode === 'output' || this.mode === 'error') {
      if (char !== CTRL_D) return this.onOutput(char);
      // Raw REPL: output, 0x04, any traceback, 0x04, then its '>' prompt.
      if (this.mode === 'output') this.mode = 'error';
      else {
        this.mode = 'raw';
        this.raw = '';
        this.wake?.();
      }
      return;
    }
    this.raw += char;
    // Its output can be right behind the Ctrl+D that says a script arrived.
    if (this.mode === 'sent' && char === CTRL_D) this.mode = 'output';
    this.wake?.();
  }

  private until(test: () => boolean, turn: number, ms = 20000): Promise<boolean> {
    return new Promise((resolve) => {
      const timer = setTimeout(() => done(false), ms);
      const done = (ok: boolean) => {
        clearTimeout(timer);
        this.wake = null;
        resolve(ok && turn === this.turn);
      };
      this.wake = () => test() && done(true);
      this.wake();
    });
  }

  /**
   * Send a script in raw-paste mode, as mpremote does. MicroPython says how
   * much it has room for, so a long script loses nothing however slow the
   * simulation is. Answers false if it stopped listening.
   */
  private async paste(code: string, turn: number): Promise<boolean> {
    this.raw = '';
    this.sim.serialWrite('\x05A\x01');
    if (!(await this.until(() => /R\x01[^]{2}/.test(this.raw), turn))) return false;
    const start = this.raw.indexOf('R\x01') + 2;
    const size = this.raw.charCodeAt(start) + 256 * this.raw.charCodeAt(start + 1);
    this.raw = this.raw.slice(start + 2);
    const bytes = String.fromCharCode(...new TextEncoder().encode(code));
    let room = size;
    for (let at = 0; at < bytes.length; ) {
      if (!room || this.raw) {
        if (!(await this.until(() => this.raw.length > 0, turn))) return false;
        if (this.raw.includes(CTRL_D)) return false;
        room += size * this.raw.length;
        this.raw = '';
      }
      const piece = bytes.slice(at, at + room);
      this.sim.serialWrite(piece);
      at += piece.length;
      room -= piece.length;
    }
    // The end of the script, which MicroPython answers with a Ctrl+D of its own.
    this.mode = 'sent';
    this.sim.serialWrite(CTRL_D);
    return true;
  }

  /** Switch the Pico on, with these files already on it. */
  async boot(files: FileMap = {}) {
    const turn = ++this.turn;
    this.sim.stop();
    this.setState('booting');
    this.mode = 'boot';
    this.raw = '';
    await this.sim.loadMicroPython(Object.entries(files).map(([name, content]) => ({ name, content })));
    if (turn !== this.turn) return false;
    const mcu = this.sim.getMCU();
    hookFlash(mcu);
    // Velxio takes the USB port alone for the console; hear UART0 here as well.
    const sent = mcu.uart[0].onByte;
    mcu.uart[0].onByte = (byte: number) => { sent?.(byte); this.onUart0(String.fromCharCode(byte)); };
    this.onChip();
    this.sim.start();
    if (!(await this.until(() => this.raw.includes('>>> '), turn))) return false;
    this.mode = 'repl';
    this.onOutput('>>> ');
    this.setState('ready');
    return true;
  }

  /** mpremote run: soft reset, then the script, with its output coming back. */
  async run(code: string): Promise<boolean> {
    if (this.state === 'off' || this.state === 'booting') return false;
    const turn = ++this.turn;
    this.setState('running');
    this.mode = 'raw';
    this.raw = '';
    this.sim.serialWrite('\r' + CTRL_C + CTRL_C + '\r' + CTRL_A);
    if (!(await this.until(() => this.raw.includes('raw REPL; CTRL-B to exit\r\n>'), turn))) return false;
    this.raw = '';
    this.sim.serialWrite(CTRL_D);
    if (!(await this.until(() => /soft reboot[^]*raw REPL; CTRL-B to exit\r\n>?/.test(this.raw), turn))) return false;
    this.raw = '';
    if (!(await this.paste(code, turn))) return false;
    if (!(await this.until(() => this.mode === 'raw', turn, 2 ** 31 - 1))) return false;
    this.prompt();
    return true;
  }

  private prompt() {
    this.mode = 'banner';
    this.raw = '';
    this.sim.serialWrite(CTRL_B);
    this.setState('ready');
  }

  /** Ctrl+C: the running script stops and tidies up, as it would on the desk. */
  interrupt() {
    this.sim.serialWrite(CTRL_C);
  }

  /** What someone types at the prompt, or into a script that reads input(). */
  type(text: string) {
    this.sim.serialWrite(String.fromCharCode(...new TextEncoder().encode(text)));
  }

  /** What something wired to GP1 sends to the Pico's UART0. */
  uart0(text: string) {
    for (const char of text) this.sim.queueUartByte(0, char.charCodeAt(0));
  }

  /** The BOOTSEL button. Pressed, it pulls the flash chip-select line low. */
  bootsel(down: boolean) {
    this.sim.getMCU()?.qspi[1].setInputValue(!down);
  }
}

/**
 * Let programs save files. The Pico's ROM writes its flash chip through a
 * serial port that rp2040js does not model, so a save fails (OSError 36).
 * Here the ROM's two flash functions stop the chip at their first
 * instruction, and the page changes the flash instead.
 */
function hookFlash(mcu: any) {
  const rom = mcu.bootrom as Uint32Array;
  const half = (at: number) => (rom[at >> 2] >>> ((at & 2) * 8)) & 0xffff;
  const entries = new Map<number, 'erase' | 'program'>();
  for (let at = half(0x14); half(at); at += 4) {
    const name = String.fromCharCode(half(at) & 0xff, half(at) >> 8);
    if (name === 'RE') entries.set(half(at + 2) & ~1, 'erase');
    if (name === 'RP') entries.set(half(at + 2) & ~1, 'program');
  }
  for (const at of entries.keys()) {
    const shift = (at & 2) * 8;
    rom[at >> 2] = ((rom[at >> 2] & ~(0xffff << shift)) | (0xbe00 << shift)) >>> 0; // BKPT 0
  }
  const other = mcu.onBreak;
  mcu.onBreak = (code: number) => {
    const { core } = mcu;
    const at = core.PC - (core.breakRewind ?? 0);
    const what = entries.get(at) ?? entries.get(core.PC) ?? entries.get(core.PC - 2);
    if (!what) return other(code);
    const [offset, a, b] = [core.registers[0], core.registers[1], core.registers[2]];
    if (what === 'erase') mcu.flash.fill(0xff, offset, offset + a);
    else for (let i = 0; i < b; i++) mcu.flash[offset + i] &= mcu.readUint8(a + i);
    core.PC = core.registers[14] & ~1;
  };
}
