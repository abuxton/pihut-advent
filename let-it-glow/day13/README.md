# Day 13 – Say It from a Flipper Zero (bonus)

**Box:** none, it's a bonus. The [Day 12](../day12/README.md) circuit, plus a [Flipper Zero](https://flipper.net) and 5 male-to-male jumper wires. The ones from the [Day 11](../day11/README.md) box, the keypad's, are just right. Put them back in that box when you've finished.

[Day 12.5](../day12.5/README.md) without the computer. Build a message on the Flipper, send it down a wire, and it scrolls on the LCD. [`say.js`](say.js) on the Flipper does `say.sh`'s job; [`scroller.py`](scroller.py) on the Pico is Day 12.5's scroller with an ear on the wire.

**Tested on a real Flipper Zero and Pico**, on the Flipper's standard firmware, 1.5.1. No add-on boards needed, just an SD card.

## Lesson

```bash
./let-it-glow/day13/teach.sh --help      # what's covered, modes, keys
./let-it-glow/day13/teach.sh --dry-run   # read it all, run nothing
./let-it-glow/day13/teach.sh             # step by step
```

## Set it up

**1. Put the scroller on the Pico**, over its own USB, as `main.py` so it starts by itself:

```bash
.venv/bin/python -m mpremote cp let-it-glow/day13/scroller.py :main.py + reset
```

**2. Put the app on the Flipper.** In qFlipper's File manager, drag `say.js` into `SD Card/apps/Scripts/`.

**3. Unplug the Pico's USB, then wire it up** with the Day 11 jumpers. The Day 12 circuit stays as it is.

| Flipper | Pico | What for |
|---|---|---|
| 13 (TX) | GP1 (pin 2) | messages to the Pico |
| 14 (RX) | GP0 (pin 1) | the Pico's answer |
| 11 (GND) | GND (pin 38, with the LCD's) | always needed |
| 1 (5V) | the breadboard's + rail | power, **only when the Pico's USB is unplugged** |

Pin 40's lane gets crowded, so the fifth jumper takes it to the + rail:

| From | To |
|---|---|
| VBUS (pin 40) | the + rail, on the Pico's pin 40 side |
| the LCD's VCC and the strand's power | the + rail, moved from pin 40's lane |

Try the rail on the Pico's USB first, before the Flipper goes on: the LCD and strand should light as on Day 12.

- **Never have the Flipper's 5V wire and the Pico's USB connected together:** that joins two power supplies.
- **Only 5V on that rail.** The temperature sensor stays on 3V3 (pin 36). Check no old wire from Day 6 is still in the rail, and if your breadboard's rail has a gap halfway, keep everything on one half.
- **Use 5V, not the Flipper's 3V3.** The LCD and strand take their power from VBUS, and 3V3 into VSYS runs the Pico but leaves VBUS, and so both of them, dead.
- To try it first without the power wire, leave pin 1 off and power the Pico from its USB as usual.

**4. Turn the power on:** on the Flipper, GPIO > 5V on GPIO > ON. It stays on when you leave that menu. The last message appears on the LCD.

## Say something

Apps > Scripts > `say`. The top of the menu says which row you're writing, `Top:` or `Bottom:`, and the end of it.

| Menu | Does |
|---|---|
| Add words | the keyboard. `_` is a space; hold OK for a capital |
| Add picture or symbol | the 8 emoticons, and `! ? . , ' - : &`, which the keyboard hasn't got |
| Send to the Pico | sends both rows, and says if the Pico answered |
| Top or bottom row | which row the next piece goes on. Switch back and forth as often as you like |
| Undo last piece | takes the last piece off the row you're writing |
| Clear... | the top row, the bottom row, or both |
| Show the message | both rows on one screen |

Back returns to the menu, and from the menu leaves the app. Turn 5V on GPIO off when you've finished, take the wires out and put them back in the Day 11 box.

## How they talk

A serial port, or UART: one wire each way, both ends set to the same speed (115200). Each message is one line.

```
Flipper → Pico   SAY Merry Christmas /tree
Pico → Flipper   SAID
```

The Pico answers once the message is saved in `message.txt`, so it's still there after a restart. Anything that doesn't start with `SAY ` is ignored as noise.

## If it doesn't work

1. **"No answer" on the Flipper:** 5V on GPIO is off (a script can't switch it on, so it's GPIO > 5V on GPIO > ON), the scroller isn't running (BOOTSEL stops it until the next restart), it's Day 12.5's instead of this one, or 13 and 14 are swapped.
2. **LCD and strand dark:** 5V on GPIO is off, or the power wire is on 3V3.
3. **`ImportError: no module named 'pico_i2c_lcd'`:** the Day 12 libraries aren't on the Pico. Run `./let-it-glow/day12/teach.sh --from 14`.
4. **`mpremote` can't get in through the Flipper:** the scroller keeps GP0 and GP1 for itself, even if your `boot.py` puts the REPL there. Use the Pico's own USB.

**Take `main.py` off before you start another project:** `.venv/bin/python -m mpremote rm :main.py`
