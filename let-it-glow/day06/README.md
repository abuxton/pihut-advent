# Day 6 – See the RGB

**Box:** 2× 10 mm RGB addressable LEDs, 6× male-to-male jumper wires
**Guide:** [The Pi Hut – Day 6](https://thepihut.com/blogs/raspberry-pi-tutorials/let-it-glow-maker-advent-calendar-day-6-see-the-rgb)

Two LEDs, any colour you like, each set over a single data wire.

> **Warning:** some activities have fast flashing lights, which may not be suitable for people with photosensitive epilepsy.

## Lesson

```bash
./let-it-glow/day06/teach.sh --help      # what's covered, modes, keys
./let-it-glow/day06/teach.sh --dry-run   # read it all, run nothing
./let-it-glow/day06/teach.sh             # step by step
```

## Wiring

**Unplug USB before wiring.** **Clear the board:** the bar graph, network resistor, DIP switch and all their wires come out.

```
VBUS 5 V (pin 40) ──► red (+) rail
GND      (pin 3)  ──► blue (–) rail

LED legs, left to right:   1 = 5 V   2 = DATA OUT (longest)   3 = GND   4 = DATA IN

LED 1: leg 1 ──► red rail, leg 3 ──► blue rail, leg 4 ──► GP2 (pin 4)
LED 2: leg 1 ──► red rail, leg 3 ──► blue rail, leg 4 ──► GP5 (pin 7)
leg 2 is not connected on either LED
```

- **VBUS is 5 V.** It goes only to the LEDs' leg 1, **never to a GP pin**.
- The legs are different lengths on purpose. Find the **longest (leg 2)** and count from there.
- The LEDs aren't chained: each has its own data pin, so DATA OUT stays unused.
- The guide doesn't say what to keep for Day 7. Leave the LEDs in until it does.

## Colour order

A colour is three numbers from 0 to 255. With these LEDs, **the first number is green and the second is red**, so red is `(0, 255, 0)`. That's because MicroPython's `neopixel` module expects the more common type of LED, which wants green first, so it swaps your first two numbers before sending them. These LEDs want red first, so the swap goes the wrong way. [`06_rainbow.py`](06_rainbow.py) sets `ORDER = (0, 1, 2, 3)` to send the numbers as given, so `(255, 0, 0)` is red again.

## Scripts

| Script | What it does | New idea |
|---|---|---|
| [`01_one_colour.py`](01_one_colour.py) | Guide: one colour | `neopixel`, `fill()`, `write()` |
| [`02_colour_variables.py`](02_colour_variables.py) | Guide: named colours | tuples in variables |
| [`03_cycle.py`](03_cycle.py) | Guide: cycle through colours (**fast flashing**) | a list of colours |
| [`04_fade.py`](04_fade.py) | Guide: fade up and down | `range()`, `reversed()` |
| [`05_two_leds.py`](05_two_leds.py) | Guide: pass the light between LEDs | two LEDs, two pins |
| [`06_rainbow.py`](06_rainbow.py) | Extra: rainbow in true RGB | `ORDER`, a colour wheel, brightness |
| [`07_candles.py`](07_candles.py) | Extra: two flickering candles | `random` for natural flicker |

The guide activities are written from the Pi Hut guide's structure, not copied from it. Check them against the guide if anything behaves differently.

## If an LED doesn't light

1. **Nothing at all:** check the rails. VBUS (pin 40) on red, GND (pin 3) on blue, leg 1 on red, leg 3 on blue.
2. **Still nothing:** the data wire is on leg 2 (DATA OUT) instead of leg 4 (DATA IN).
3. **Wrong colours:** that's the colour order, not a fault. See above.
4. **LED 2 does LED 1's job:** the two data wires are swapped.
5. **One LED dark, the other fine:** that LED is probably in **back to front**, legs 4-3-2-1 instead of 1-2-3-4. Its GND isn't connected and the data wire is on its 5 V leg, so the code runs without errors but nothing lights. Find the longest leg (2): it must be **second from the left**. To confirm, run the pin check in `teach.sh`: a healthy data pin reads 1 with the pull-up and 0 with the pull-down. A pin that reads **0 both times** is tied to ground.
