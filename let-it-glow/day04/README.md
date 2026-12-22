# Day 4 – Brilliant Bar Graphs

**Box:** 5-segment bar graph display, network resistor, 6× male-to-male jumper wires
**Guide:** [The Pi Hut – Day 4](https://thepihut.com/blogs/raspberry-pi-tutorials/let-it-glow-maker-advent-calendar-day-4-brilliant-bar-graphs)

Five LEDs in one package, and the list that drives them.

## Lesson

```bash
./let-it-glow/day04/teach.sh --help      # what's covered, modes, keys
./let-it-glow/day04/teach.sh --dry-run   # read it all, run nothing
./let-it-glow/day04/teach.sh             # step by step
```

## Wiring

**Unplug USB before wiring.** Remove Day 2's LED and its 100 Ω resistor. **Keep the Day 3 buttons** (3V3 rail → buttons → GP2 and GP3).

```
GP13 (pin 17) ──► segment 1 anode ┐
GP12 (pin 16) ──► segment 2 anode │   bar graph     cathodes (flat-corner side)
GP11 (pin 15) ──► segment 3 anode ├── straddles ──► network resistor pins
GP10 (pin 14) ──► segment 4 anode │   the gap       network resistor dot pin ──► GND (pin 18)
GP9  (pin 12) ──► segment 5 anode ┘
```

- The bar graph's **flat corner marks the cathode (–) side**. Put it on the lower side of the breadboard.
- The network resistor's **dot pin** (next to the letter A) is the common pin. It goes to GND and is **not** in a lane with the bar graph.
- **Skip pin 13**: it's GND, between GP10 (pin 14) and GP9 (pin 12).
- **Leave the circuit in place for Day 5.**

## The network resistor

Five resistors in one strip, one end of each joined to the common dot pin. The value is printed on the body. A code like `331` is 33 followed by one zero: 330 Ω. Each LED gets its own resistor, so every segment is equally bright however many are lit. With one shared resistor, they'd dim as more came on.

## Scripts

| Script | What it does | New idea |
|---|---|---|
| [`01_segment_test.py`](01_segment_test.py) | Guide: light each segment in turn | five outputs, written out by hand |
| [`02_lists.py`](02_lists.py) | Guide: the same, with a list | lists, `for led in segments` |
| [`03_scanner.py`](03_scanner.py) | Guide: sweep left and right | `reversed()` |
| [`04_random.py`](04_random.py) | Guide: random twinkle | indexes start at 0, `random.randint` |
| [`05_button_bar.py`](05_button_bar.py) | Guide: buttons fill and empty the bar | nested `if`/`else`, `pass` |
| [`06_binary_counter.py`](06_binary_counter.py) | Extra: count 0–31 in binary | bits, `>>` and `&` |
| [`07_level_meter.py`](07_level_meter.py) | Extra: debounced level meter | functions, `enumerate`, `min`/`max` |

The guide activities are written from the Pi Hut guide's structure, not copied from it. The guide page was cut off when it was read, so the activities come from a summary of it. Check them against the guide if anything behaves differently.

## If a segment doesn't light

1. **None light:** the bar graph is upside down (flat corner at the bottom), or the dot pin isn't on GND.
2. **One doesn't light:** its jumper is in the wrong lane, or its leg isn't pushed in.
3. **Wrong order:** two GP jumpers are swapped.
4. **Faint or flickering:** run the lesson's wiggle test and reseat that leg.
