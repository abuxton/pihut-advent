# Day 3 – Incredible Inputs

**Box:** red and green 12 mm square tactile buttons (with caps), 5× male-to-male jumper wires
**Guide:** [The Pi Hut – Day 3](https://thepihut.com/blogs/raspberry-pi-tutorials/let-it-glow-maker-advent-calendar-day-3-incredible-inputs)

Your first inputs: two buttons tell the Pico what to do with yesterday's LED.

## Lesson

```bash
./let-it-glow/day03/teach.sh --help      # what's covered, modes, keys
./let-it-glow/day03/teach.sh --dry-run   # read it all, run nothing
./let-it-glow/day03/teach.sh             # step by step
```

## Wiring

**Unplug USB before wiring.** Keep Day 2's LED circuit (GP14 → 100 Ω → LED → GND).

```
3V3 OUT (pin 36) ──► red (+) rail
red (+) rail ──► green button ──► GP3 (pin 5)
red (+) rail ──► red button   ──► GP2 (pin 4)
```

- Buttons **straddle the centre gap**. Each has two pairs of legs that are always joined; pressing joins the pairs.
- Take the rail to the **top-left** leg and the GP pin from the **bottom-right** (diagonally opposite) leg.
- Pin 36 is **3V3 OUT**. Pins 39 (VSYS) and 40 (VBUS) carry up to 5 V. Don't use them.
- **Leave the circuit in place for Day 4.**

## Why a pull-down?

An input connected to nothing "floats" and reads random 0s and 1s. `Pin(2, Pin.IN, Pin.PULL_DOWN)` turns on a weak resistor inside the Pico that holds the pin at 0 V. Pressing the button connects it straight to 3.3 V, which wins, so the pin reads **0 when released and 1 when pressed**.

## Scripts

| Script | What it does | New idea |
|---|---|---|
| [`01_red_button.py`](01_red_button.py) | Guide: print when red is pressed | `Pin.IN`, `Pin.PULL_DOWN`, `if`, `==` |
| [`02_both_buttons.py`](02_both_buttons.py) | Guide: both buttons | several `if`s in one loop |
| [`03_led_on_off.py`](03_led_on_off.py) | Guide: green on, red off | inputs driving an output |
| [`04_toggle.py`](04_toggle.py) | Guide: one button toggles the LED | `toggle()` |
| [`05_counter.py`](05_counter.py) | Guide: count up and down | variables, `count = count + 1` |
| [`06_blinky_counter.py`](06_blinky_counter.py) | Guide: counter with an LED blink | feedback |
| [`07_clean_toggle.py`](07_clean_toggle.py) | Extra: one toggle per press, however long you hold | edge detection, debouncing |
| [`08_reaction_game.py`](08_reaction_game.py) | Extra: two-player reaction game | `random`, `time.ticks_ms()`, return values |

The guide activities are written from the Pi Hut guide's structure, not copied from it. Check them against the guide if anything behaves differently.

## If a button doesn't work

1. **Always reads 1:** the button is turned 90°, or a jumper is on the wrong leg. Turn it a quarter turn, or use the diagonally opposite leg.
2. **Never reads 1:** the rail isn't connected to 3V3 OUT (pin 36), or a jumper isn't in the button's lane.
3. **Colours swapped:** the GP2 and GP3 jumpers are the wrong way round.
4. **Button pops out:** press it in firmly, or move it along the breadboard.
