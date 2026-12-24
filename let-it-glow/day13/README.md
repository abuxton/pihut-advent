# Day 13 – Say It from a Flipper Zero (bonus)

**Box:** none, it's a bonus. The [Day 12](../day12/README.md) circuit, plus a [Flipper Zero](https://flipper.net) and 5 male-to-male jumper wires. The ones from the [Day 11](../day11/README.md) box, the keypad's, are just right. Put them back in that box when you've finished.

[Day 12.5](../day12.5/README.md) without the computer. Build a message on the Flipper, send it down a wire, and it scrolls on the LCD. [`say.js`](say.js) on the Flipper does `say.sh`'s job; [`scroller.py`](scroller.py) on the Pico is Day 12.5's scroller with an ear on the wire. A second app, [`lights.js`](lights.js), picks what the strand does, from the pad.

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

**2. Put the apps on the Flipper.** In qFlipper's File manager, drag `say.js` and `lights.js` into `SD Card/apps/Scripts/`.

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

## Change the lights

Apps > Scripts > `lights`. It's all on the pad: **Up** and **Down** to move (hold to keep going), **OK** to send, **Back** to go back. Each OK goes straight to the strand and the Flipper's LED blinks green, and the menu stays put, so you can run up and down the list and watch.

| Menu | The strand |
|---|---|
| Brightness... | 1 to 5. 5 is as bright as Day 10, and where it starts |
| Twinkle | warm white sparkles that fade: what it does until you pick something |
| Rainbow | the whole rainbow along the strand, rolling round |
| Candy cane | red and white stripes, marching along |
| Chase | a gold light runs along a dim green strand, with a tail |
| Fire | every LED flickers red to orange |
| Sparkle | Twinkle, but red, green, gold and blue |
| Breathe | glows up and fades, a new colour each breath |
| Warm white, Red, Green, Blue, Gold, Purple | one colour, still |
| Red & green, Red, green & gold, Ice: blue & white | the colours take turns along the strand |
| Off | off. The LCD carries on |

The scroller keeps your pick in `lights.txt`, so the strand comes back the same after a restart. The message on the LCD doesn't change; `say.js` and `lights.js` can take turns as often as you like.

To add your own colour, add it to `COLOURS` and `SOLIDS` in `scroller.py`, and its label and word to the lists at the top of `lights.js`, in the same place in both lists.

## How they talk

A serial port, or UART: one wire each way, both ends set to the same speed (115200). Each message is one line.

```
Flipper → Pico   SAY Merry Christmas /tree
Pico → Flipper   SAID

Flipper → Pico   LIGHTS rainbow
Pico → Flipper   LIT

Flipper → Pico   LIGHTS level 3
Pico → Flipper   LIT
```

The Pico answers once the message is saved in `message.txt`, or the lights in `lights.txt`, so they're still there after a restart. A `LIGHTS` it doesn't know gets no answer, and anything that doesn't start with `SAY ` or `LIGHTS ` is ignored as noise.

## If it doesn't work

1. **"No answer" on the Flipper:** 5V on GPIO is off (a script can't switch it on, so it's GPIO > 5V on GPIO > ON), the scroller isn't running (BOOTSEL stops it until the next restart), it's Day 12.5's instead of this one, or 13 and 14 are swapped.
2. **LCD and strand dark:** 5V on GPIO is off, or the power wire is on 3V3.
3. **`ImportError: no module named 'pico_i2c_lcd'`:** the Day 12 libraries aren't on the Pico. Run `./let-it-glow/day12/teach.sh --from 14`.
4. **"No answer" from `lights.js` but `say.js` works:** the Pico has the old `scroller.py`, from before the lights. Copy this one on again (step 1).
5. **"No answer" with the Pico's USB plugged in:** any `mpremote` command, even `ls`, stops `main.py`. Restart it with `.venv/bin/python -m mpremote reset`, or unplug and replug, and leave `mpremote` alone after that.
6. **`mpremote` can't get in through the Flipper:** the scroller keeps GP0 and GP1 for itself, even if your `boot.py` puts the REPL there. Use the Pico's own USB.

**Take `main.py` off before you start another project:** `.venv/bin/python -m mpremote rm :main.py`
