# The simulated Pico, and how to use it again

This folder puts a working Raspberry Pi Pico on a web page. It runs real MicroPython, with the calendar's parts wired to it and a serial console underneath. The [lesson pages](../README.md) use it, and so can any other page: it needs no account, no server of its own and no build step.

## What it is

| | |
|---|---|
| Simulator | [Velxio](https://github.com/davidmonterocrespo24/velxio) 3.0.0, by David Montero Crespo and contributors |
| Exact version | commit [`dcb86dd`](https://github.com/davidmonterocrespo24/velxio/tree/dcb86dd9f38f92f26c0da79426383b77b0e32104), also in [`velxio/COMMIT`](velxio/COMMIT) |
| Underneath | [rp2040js](https://github.com/wokwi/rp2040js) 1.4.4, which emulates the Pico's chip |
| Firmware | MicroPython 1.20.0 for the plain Pico, the copy that comes with Velxio |
| Licence | **AGPL-3.0**, for this whole folder. See [Licence](#licence) |

What's Velxio's and what's ours:

- [`velxio/`](velxio) holds the 67 files of Velxio's that the player needs, unchanged. That's the simulator, not the velxio.dev editor.
- [`src/pico.ts`](src/pico.ts) talks to the simulated Pico over USB, the way `mpremote run` talks to a real one. It adds two things Velxio's simulator doesn't do: the BOOTSEL button and programs that save files.
- [`src/parts.ts`](src/parts.ts) draws the parts and connects them to the pins.
- [`src/player.ts`](src/player.ts) puts it together on the page.
- [`built/`](built) is what pages load: about 1 MB, of which 624 KB is the firmware.

Why not embed velxio.dev itself? Checked in December 2026: a saved project's embed shows the circuit but has no Run button, serial monitor or editor, and velxio.dev doesn't let other sites frame its editor.

## Add it to another page

1. Copy `built/` to your site, or load it from this one. Keep its files together.
2. Give it somewhere to go, and mount it:

```html
<link rel="stylesheet" href="built/player.css">
<div id="pico"></div>
<button id="run">Run</button>

<script type="module">
  import { mount } from './built/player.js';

  const player = mount(document.querySelector('#pico'), {
    parts: [{ type: 'led', id: 'led', x: 90, y: 285, gpio: 14 }],
    wires: [[18, 'led.C'], [19, 'led.A']],
  });

  document.querySelector('#run').addEventListener('click', () => player.run(`
from machine import Pin
import time
led = Pin(14, Pin.OUT)
while True:
    led.toggle()
    time.sleep(0.5)
`, 'blink.py'));
</script>
```

3. Serve the page over http or https. Opened straight from a disk, a browser won't load it.
4. Keep the credit and the link to this source on the page: the licence asks for it.

`player.run(code, name, files)` restarts Python and runs a script, `player.stop()` is Ctrl+C, and `player.output` is what the console shows. `files` is saved on the Pico first, as `{ 'message.txt': 'Hello' }`.

### Settings

| Setting | What it's for |
|---|---|
| `parts` | The parts, from the table below. `x` and `y` place each one: the Pico is 116 wide and 356 high, from (292, 0), in a drawing 700 wide |
| `wires` | `[pin, 'part.PIN']`, with the Pico's **physical** pin numbers, 1 to 40, as on [pico.pinout.xyz](https://pico.pinout.xyz). The wires are drawings: `gpio` on the part is what connects it, so keep the two the same |
| `files` | Files already on the Pico: `{ name: text }` |
| `fetch` | The same, from an address: `{ name: url }`, or `{ name: { url, replace: [[old, new]] } }` |
| `clock` | `true` sets the Pico's clock from the computer's before each run |

| `type` | Its own settings | Pins |
|---|---|---|
| `led` | `gpio` | `A` `C` |
| `button` | `gpio`, `colour`, `label` | `V` `P` |
| `bar` (5 LEDs) | `gpios`, segment 1 first | `S1`–`S5` `GND` |
| `dip` (5 switches) | `gpios`, switch 1 first | `S1`–`S5` `V` |
| `rgb` (one addressable LED) | `gpio`, `label`, `order` | `V` `GND` `DIN` |
| `ring`, `strand` | `gpio`, `count`, `order` | `V` `GND` `DIN` |
| `slider` | `gpio`, 26 to 28 | `V` `OUT` `GND` |
| `keypad` | `gpios`, key 1 first | `P1`–`P5` |
| `dht20` (address 0x38), `lcd` (0x27) | none: always I2C1, on GP14 and GP15 | `V` `GND` `SDA` `SCL` |
| `buzzer` | `gpio` | `P` `GND` |
| `flipper` | `lights`, as `[name, word]` pairs: UART0, on GP0 and GP1 | `V` `GND` `TX` `RX` |
| `chip` | none: a control for the chip's own temperature sensor | |

`order` is the order in which an addressable LED takes its colours: `GRB` for the ring, which is the usual one, `BGR` for the strand and `RGB` for Day 6's LEDs. [`../circuits.json`](../circuits.json) has a working example of every part.

To add a part, write a function for it in `PARTS` in `src/parts.ts`, then build.

## Build it

You need Node 20 or later. From this folder:

```bash
npm ci
npm run build
```

To move to a newer Velxio, clone it and name the clone. This copies the files the player needs into `velxio/`, takes its firmware and records the commit:

```bash
git clone https://github.com/davidmonterocrespo24/velxio.git ../../tmp/velxio
node build.mjs --from ../../tmp/velxio
```

Then change the version at the top of this page, and run some lessons: the player uses parts of the simulator that aren't meant as a public interface.

## What it can't do

- It isn't an electrical simulation. A backwards LED or a missing resistor makes no difference.
- Files saved by a program last until Reset, or until you leave the page.
- Only a plain Pico: no Wi-Fi.
- Busy code runs slower than on a real Pico. The day scripts keep up on a laptop, with one change: the LCD library's copy on the simulated Pico doesn't tidy its memory after each character (see `circuit()` in [`../build.py`](../build.py)).

## Licence

Everything in `web/player/` is under the [GNU Affero General Public License 3.0](LICENSE), because it's built from Velxio, which is. [Velxio's own terms](https://github.com/davidmonterocrespo24/velxio/blob/dcb86dd9f38f92f26c0da79426383b77b0e32104/COMMERCIAL_LICENSE.md) say that's free to use for personal and open-source projects, and that closed-source products need a paid licence from its author. The rest of this repository keeps its own [licence](../../LICENSE).

If you use it on another site, publish the source of what you serve, with any changes you made, under the same licence, and link to it from the page. If you didn't change it, a link to this folder does that.

It also contains these, with their licences in [`licences/`](licences):

| Part | Licence |
|---|---|
| [rp2040js](https://github.com/wokwi/rp2040js), and the LCD's letters from [Wokwi Elements](https://github.com/wokwi/wokwi-elements) | MIT |
| [littlefs](https://github.com/littlefs-project/littlefs), in [Wokwi's WebAssembly build](https://github.com/wokwi/littlefs-wasm) | BSD 3-Clause; the wrapper is ISC |
| [idb-keyval](https://github.com/jakearchibald/idb-keyval) | Apache 2.0 |
| [The Pico's boot ROM](https://github.com/raspberrypi/pico-bootrom-rp2040) | BSD 3-Clause, except its floating-point code: see below |
| [MicroPython 1.20.0](https://github.com/micropython/micropython/tree/v1.20.0) firmware, with the Pico SDK and TinyUSB | MIT; the SDK is BSD 3-Clause |

The boot ROM's floating-point code, by Mark Owen, has [terms of its own](https://github.com/raspberrypi/pico-bootrom-rp2040/blob/master/bootrom/mufplib.S): free on an RP2040, or under GPLv2 from its author. Velxio ships it in its open-source release and so does this copy, but nothing in those terms mentions a simulated RP2040.

The DHT20 and LCD libraries aren't here. The pages fetch them from their authors' repositories, at the same pinned versions as the terminal lessons.
