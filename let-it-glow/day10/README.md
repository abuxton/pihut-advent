# Day 10 – ULTRA Blinky

**Box:** 15-LED addressable RGB dot strand (5V, data in, GND; no data out)
**Guide:** [The Pi Hut – Day 10](https://thepihut.com/blogs/raspberry-pi-tutorials/let-it-glow-maker-advent-calendar-day-10-ultra-blinky)

The Day 8 ring in a floppier shape: 15 addressable LEDs on soft wire. The same code drives it, once the pin and LED count are variables. The Day 7 slider comes back.

> **Warning:** some activities have fast flashing or moving lights, which may not be suitable for people with photosensitive epilepsy.

## Lesson

```bash
./let-it-glow/day10/teach.sh --help      # what's covered, modes, keys
./let-it-glow/day10/teach.sh --dry-run   # read it all, run nothing
./let-it-glow/day10/teach.sh             # step by step
```

## Wiring

**Unplug USB before wiring.** **Start fresh:** take out the ring, the DHT20 and every wire, including the Day 6 rail wires. Only the Pico stays.

```
strand: striped wire on the left, a gap, then the other two (stuck together)

striped  5V   ──► VBUS (pin 40)
middle   DIN  ──► GP2  (pin 4)
right    GND  ──► GND  (pin 3)

slider (same place as Day 7)

single front leg ──► GND       (pin 28)
top-left leg     ──► 3V3 OUT   (pin 36)
top-right leg    ──► GP28/ADC2 (pin 34)
```

- **The striped wire is 5V.** Getting it wrong can damage the strand.
- The slider takes 3.3 V from pin 36, never 5 V.
- **Leave the circuit as it is for Day 11.**

## Colour order and brightness

Each LED takes three bytes, and strands don't all agree on the order. MicroPython's `neopixel` assumes green, red, blue (`ORDER = (1, 0, 2, 3)`), which suits the Day 8 ring. The Pi Hut warns that some strands differ and suggests the Day 6 fix, `ORDER = (0, 1, 2, 3)`. **Mine was neither:** with the Day 6 fix, red came out blue. [`00_colour_order.py`](00_colour_order.py) lit one LED per byte and showed **blue, green, red**, so the scripts here set:

```python
strand.ORDER = (2, 1, 0, 3)   # where red, green and blue go on the wire
```

`ORDER` is (position of red, position of green, position of blue, 3), counting from 0. Run `00_colour_order.py` and read off your first three LEDs:

| LEDs 1, 2, 3 show | Your strand | `ORDER` |
|---|---|---|
| green, red, blue | GRB (like the ring) | delete the line: the default is right |
| red, green, blue | RGB (like Day 6) | `(0, 1, 2, 3)` |
| blue, green, red | BGR (mine) | `(2, 1, 0, 3)` |
| blue, red, green | BRG | `(1, 2, 0, 3)` |

The guide's odds-and-evens activities use 255. These scripts use 50 or less: still bright, and easier on the eyes and the USB port.

## Stopping a script

The looping scripts stop with **Ctrl+C** or the Pico's own **BOOTSEL** button. They wait with `pause()` instead of `time.sleep()`, and `pause()` checks [`rp2.bootsel_button()`](../day01/07_bootsel_button.py) every 10 ms. A press raises `KeyboardInterrupt`, just like Ctrl+C, so the script's `except` switches the strand off. Don't hold BOOTSEL while plugging in: that starts the Pico in firmware mode.

## Scripts

| Script | What it does | New idea |
|---|---|---|
| [`00_colour_order.py`](00_colour_order.py) | Extra: find your strand's colour order | `ORDER`, bytes on the wire |
| [`01_strand_test.py`](01_strand_test.py) | Guide 1: all 15 red for 10 s | `NeoPixel(Pin(2), 15)`, `ORDER` |
| [`02_bounce_variables.py`](02_bounce_variables.py) | Guide 2: Day 8's bounce, re-used (**fast**) | variables for pin, count, colour; BOOTSEL to stop |
| [`03_pulse.py`](03_pulse.py) | Guide 3: a bright pulse runs down a dim strand | `range(start, stop, step)` |
| [`04_odds_evens.py`](04_odds_evens.py) | Guide 4: evens red, odds green | modulo `%` |
| [`05_flashing_odds_evens.py`](05_flashing_odds_evens.py) | Guide 5: swap them twice a second (**flashing**) | a function with two colours |
| [`06_strand_slider.py`](06_strand_slider.py) | Guide 6: slider sets how many LEDs are lit | ADC range → LED count |
| [`07_candy_cane.py`](07_candy_cane.py) | Extra: red and white stripes marching along | modulo with an offset |
| [`08_twinkle.py`](08_twinkle.py) | Extra: gentle twinkling fairy lights | a list of brightness levels |
| [`09_slider_smooth.py`](09_slider_smooth.py) | Extra: Guide 6 reaching 0 and 15, no twitching | averaging, dead zones |

The guide activities are written from the Pi Hut guide's structure, not copied from it. Check them against the guide if anything behaves differently. Guides 3 and 6 each have a second version in the guide; here they're a switch at the top (`PULSE_WHITE`, `RANDOM`).

## If the strand doesn't light

1. **Nothing at all:** the striped wire is on VBUS (pin 40) and the right-hand wire on GND (pin 3).
2. **Still nothing:** the middle wire is data, on GP2 (pin 4).
3. **Wrong colours:** run `00_colour_order.py` and set `ORDER` to match.
4. **Slider does nothing:** GP28 (pin 34), 3.3 V on pin 36, GND on pin 28. Works backwards? Swap the two outer wires.
5. **Still nothing:** the Pi Hut asks you to contact their support.
