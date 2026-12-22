# Day 11 – Merry Membrane

**Box:** 1×4 membrane keypad, 5-way extra-long header strip, 5× male-to-male jumper wires
**Guide:** [The Pi Hut – Day 11](https://thepihut.com/blogs/raspberry-pi-tutorials/let-it-glow-maker-advent-calendar-day-11-merry-membrane)

Four keys on a sticky, flat pad. Each key is a switch between the keypad's 3.3 V pin and its own GPIO pin, so it reads like the Day 3 buttons. The Day 10 strand stays; the Day 2 block LED comes back.

> **Warning:** activity 3 and the vault extra flash the lights.

## Lesson

```bash
./let-it-glow/day11/teach.sh --help      # what's covered, modes, keys
./let-it-glow/day11/teach.sh --dry-run   # read it all, run nothing
./let-it-glow/day11/teach.sh             # step by step
```

## Wiring

**Unplug USB before wiring.** **Keep the strand** from Day 10. **Take the slider out.**

```
keypad: push the header strip into its socket (it won't go all the way: don't force it),
then into the breadboard where the slider was. Pins, left to right:

1  3.3V   ──► 3V3 OUT (pin 36)
2  key 2  ──► GP10    (pin 14)
3  key 1  ──► GP11    (pin 15)
4  key 4  ──► GP12    (pin 16)
5  key 3  ──► GP13    (pin 17)

block LED (back from Day 2, top left of the board)

GP6 (pin 9) ──► resistor ──► LED anode (+, text side)
                             LED cathode (–) ──► GND (pin 8)

strand (unchanged from Day 10)

striped  5V   ──► VBUS (pin 40)
middle   DIN  ──► GP2  (pin 4)
right    GND  ──► GND  (pin 3)
```

- **The keys aren't in pin order.** Key 1 is on GP11 and key 2 on GP10; keys 3 and 4 swap the same way. Some keypads are wired the other way round. Run [`00_key_finder.py`](00_key_finder.py) to check yours.
- The keypad takes 3.3 V from pin 36, never 5 V.
- **The header only sits in the keypad's socket by friction**, and pressing keys works it loose. If a key goes dead, push the header back in before blaming the code.
- Any resistor from 100 Ω to about 330 Ω is fine for the LED. Day 2's 100 Ω is ideal.
- **Leave the circuit as it is for Day 12.**

## How the keypad works

Pin 1 is common to all four keys. Pressing a key joins pin 1 (3.3 V) to that key's pin. Each GPIO is set up with `Pin.PULL_DOWN`, which holds it at 0 when nothing's pressed, so:

| Key | Reads |
|---|---|
| up | 0 (pulled down) |
| pressed | 1 (joined to 3.3 V) |

Bigger keypads (3×4, 4×4) have more than one row pin, and you scan rows against columns. This one has one row, so each key is just a button.

## Stopping a script

As on Day 10, the looping scripts stop with **Ctrl+C** or the Pico's own **BOOTSEL** button. They wait with `pause()`, which checks `rp2.bootsel_button()` every 10 ms and raises `KeyboardInterrupt` like Ctrl+C, so each script's clean-up runs.

## Debugging a flaky keypad

The keypad's header only sits in its socket by friction, so keys come and go: mine had keys 2 and 3 working and 1 and 4 dead, and a different set after restarting. Keys 1 and 4 are on header pins 3 and 4, side by side, so a slightly tilted header loses that pair.

So activity 2 onwards has a `DEBUG` switch at the top. With it on, every change on the key pins prints:

```
keys 1 2 3 4: 0 1 0 0
keys 1 2 3 4: 0 0 0 0
```

If you press a key and its number stays 0, the Pico isn't seeing it. Push the header back in and press again; there's no need to restart the script. Set `DEBUG = False` once it behaves (in the vault it prints the code, and in the reaction game it costs you milliseconds).

## One press, one action

Activity 1 prints `Button 1` again every 0.3 s for as long as you hold the key. The guide's fix (activity 4) is a `state` variable: after a press it's 1, and nothing new is read until every key is up again:

```python
elif state == 1 and key1.value() == key2.value() == key3.value() == key4.value() == 0:
    state = 0
```

That's Python's chained comparison: true only when all four read 0. The guide calls the 0.1 s delay "not a perfect solution" to switch bounce; interrupts are the next step up.

## Scripts

| Script | What it does | New idea |
|---|---|---|
| [`00_key_finder.py`](00_key_finder.py) | Extra: which GPIO each key is on | detecting a key going down |
| [`01_keypad_test.py`](01_keypad_test.py) | Guide 1: print which key is pressed | `Pin.PULL_DOWN` |
| [`02_colour_selector.py`](02_colour_selector.py) | Guide 2: keys pick colour pairs for the strand | function arguments |
| [`03_push_to_flash.py`](03_push_to_flash.py) | Guide 3: hold a key to flash the block LED (**flashing**) | `while` inside `while` |
| [`04_one_press_one_print.py`](04_one_press_one_print.py) | Guide 4: one print per press | a `state` variable, chained `==` |
| [`05_secret_presents.py`](05_secret_presents.py) | Guide 5: a 4-key passcode unlocks a present list | lists, `append()`, `global` |
| [`06_keypad_modes.py`](06_keypad_modes.py) | Extra: keys pick candy cane, twinkle, rainbow or off | one frame per loop, keys checked between |
| [`07_present_vault.py`](07_present_vault.py) | Extra: the passcode with lights and a lockout (**flashing**) | a wait-for-release function |
| [`08_reaction_game.py`](08_reaction_game.py) | Extra: whack-a-light reaction timer | `time.ticks_ms()`, `ticks_diff()` |

The guide activities are written from the Pi Hut guide's structure, not copied from it. Check them against the guide if anything behaves differently. Colour values are 50 or less, as on Day 10.

## If a key does nothing

1. **A key worked, then stopped:** push the header back into the keypad's socket. It only sits there by friction, and pressing keys tugs the ribbon loose. Check it first, every time. Taping the ribbon to the desk helps.
   With `DEBUG = True` (activity 2 on), a pressed key that still prints 0 is a connection problem, not your code.
2. **No key works:** keypad pin 1 goes to 3V3 OUT (pin 36), and the header is pushed firmly into the keypad.
3. **One key doesn't work:** check its jumper. Keypad pins 2 to 5 go to physical pins 14 to 17.
4. **Wrong key number:** run `00_key_finder.py`. If yours reads 4 3 2 1, reverse the passcode or swap the pins in the scripts.
5. **Keys fire on their own:** every key pin needs `Pin.PULL_DOWN`, or it floats.
6. **Block LED dark:** check each leg is in the same lane as its wire: the block LED's legs are close together, and a jumper one hole out misses the leg completely (that was mine). Then check it isn't backwards (text side is +) and the resistor goes to GP6 (pin 9). To test the LED without the keypad: `.venv/bin/python -m mpremote exec "from machine import Pin; import time; l=Pin(6, Pin.OUT); [(l.toggle(), time.sleep(0.5)) for _ in range(20)]"`
