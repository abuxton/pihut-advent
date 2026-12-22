# Day 5 – Switch the DIP

**Box:** 5-way DIP switch, 5× male-to-male jumper wires
**Guide:** [The Pi Hut – Day 5](https://thepihut.com/blogs/raspberry-pi-tutorials/let-it-glow-maker-advent-calendar-day-5-switch-the-dip)

Five switches that stay where you put them, driving Day 4's bar graph.

## Lesson

```bash
./let-it-glow/day05/teach.sh --help      # what's covered, modes, keys
./let-it-glow/day05/teach.sh --dry-run   # read it all, run nothing
./let-it-glow/day05/teach.sh             # step by step
```

## Wiring

**Unplug USB before wiring.** Remove the Day 3 buttons, but **keep the 3V3 OUT (pin 36) jumper to the red rail**. **Keep the Day 4 bar graph** (GP13–GP9, dot pin to GND).

```
red 3.3 V rail ──► top leg of each switch   (5 spare jumpers)

switch 1 bottom leg ──► GP6 (pin 9)
switch 2 bottom leg ──► GP5 (pin 7)          (skip pin 8: it's GND)
switch 3 bottom leg ──► GP4 (pin 6)
switch 4 bottom leg ──► GP3 (pin 5)
switch 5 bottom leg ──► GP2 (pin 4)
```

- The DIP switch straddles the centre gap in the rightmost holes. Each lever joins its top and bottom leg when ON.
- Inputs use `Pin.PULL_DOWN`, like Day 3: **0 when OFF, 1 when ON**. Nothing goes to GND.
- You need **ten** jumpers: five from today's box and five spares from earlier boxes.
- Change levers with a cocktail stick, not anything metal, and hold the switch body while you do it.
- **Leave the circuit in place.** The guide says what to keep on Day 6.

## Scripts

| Script | What it does | New idea |
|---|---|---|
| [`01_dip_on.py`](01_dip_on.py) | Guide: report which switches are ON | five inputs |
| [`02_on_off.py`](02_on_off.py) | Guide: report ON or OFF | `else` |
| [`03_dip_leds.py`](03_dip_leds.py) | Guide: each switch lights its segment | inputs driving outputs |
| [`04_functions.py`](04_functions.py) | Guide: switches pick a sweep pattern | `def`, calling functions, `elif` |
| [`05_and.py`](05_and.py) | Guide: two switches needed | `and` |
| [`06_or.py`](06_or.py) | Guide: either switch will do | `or` |
| [`07_mirror_short.py`](07_mirror_short.py) | Extra: Activity 3 the short way | list comprehensions, `zip()` |
| [`08_binary_number.py`](08_binary_number.py) | Extra: read the switches as 0–31, find the secret | binary, return values |

The guide activities are written from the Pi Hut guide's structure, not copied from it. Check them against the guide if anything behaves differently.

## If a switch doesn't work

1. **Reads 1 when OFF:** the switch is turned 90°, or a jumper is on the wrong leg.
2. **Reads 0 when ON:** its top leg isn't on the 3.3 V rail, or the rail lost its 3V3 OUT jumper.
3. **Wrong switch responds:** two GP jumpers are swapped.
4. **Lever won't move:** support the body and use a cocktail stick.
