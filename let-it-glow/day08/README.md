# Day 8 – Rainbow Ring

**Box:** 12-LED addressable RGB ring, 3× male-to-male jumper wires
**Guide:** [The Pi Hut – Day 8](https://thepihut.com/blogs/raspberry-pi-tutorials/let-it-glow-maker-advent-calendar-day-8-rainbow-ring)

Twelve addressable LEDs on one data wire. Light them one at a time, in patterns, spinning, bouncing and at random.

> **Warning:** some activities have fast flashing or moving lights, which may not be suitable for people with photosensitive epilepsy.

## Lesson

```bash
./let-it-glow/day08/teach.sh --help      # what's covered, modes, keys
./let-it-glow/day08/teach.sh --dry-run   # read it all, run nothing
./let-it-glow/day08/teach.sh             # step by step
```

## Wiring

**Unplug USB before wiring.** **Take out the two Day 6 LEDs and their data wires** (GP2, GP5). The ring uses GP2 too, so LED 1 would otherwise copy the ring's first LED. **Keep the rail wires** (VBUS pin 40 → red, GND pin 3 → blue) and **keep the Day 7 slider**.

```
ring faces forwards, top-right corner of the breadboard; pins are labelled on the back

ring pin 1  DIN  ──► GP2 (pin 4)
ring pin 2  5V   ──► red (+) rail   (VBUS, pin 40)
ring pin 3  GND  ──► blue (–) rail  (GND, pin 3)
ring pin 4  DOUT     not connected (it's for chaining another ring)
```

- The guide wires the ring straight to pins 40 and 3. Since Day 6 those already feed the rails, so the rails do the same job.
- **5 V only goes to ring pin 2**, never to a GP pin, and the slider still takes 3.3 V from pin 36.
- **Leave the circuit as it is for Day 9.**

## Colour order and brightness

Unlike the Day 6 LEDs, the ring is the common type MicroPython's `neopixel` expects, so colours are ordinary **R, G, B**: `(10, 0, 0)` is red, no `ORDER` fix needed.

The ring is **very bright**. The guide keeps most values around 10 out of 255. Twelve LEDs at full white also draw a lot of current from USB, so don't go there.

## Scripts

| Script | What it does | New idea |
|---|---|---|
| [`01_one_led.py`](01_one_led.py) | Guide 1: one LED red | `NeoPixel(pin, 12)`, `ring[0]` |
| [`02_four_leds.py`](02_four_leds.py) | Guide 2: four LEDs blue | set several, one `write()` |
| [`03_list_loop.py`](03_list_loop.py) | Guide 2b: the same from a list | list + `for` loop |
| [`04_delay.py`](04_delay.py) | Guide 3: one at a time | `sleep()` inside the loop |
| [`05_spin.py`](05_spin.py) | Guide 4: spinning light | `while True` around a `for` |
| [`06_bounce.py`](06_bounce.py) | Guide 5: there and back (**fast**) | `range(12)`, `reversed()` |
| [`07_colour_wheel.py`](07_colour_wheel.py) | Guide 6: random colour each lap (**fast**) | `random.randint()`, `FILL` switch |
| [`08_random_ring.py`](08_random_ring.py) | Guide 7: random LED, random colour (**fast flashing**) | random index |
| [`09_rainbow.py`](09_rainbow.py) | Extra: a turning rainbow | colour wheel spread over 12 LEDs |
| [`10_slider_speed.py`](10_slider_speed.py) | Extra: slider sets spin speed (**fast at one end**) | ADC as a delay, `%` to wrap |
| [`11_slider_gauge.py`](11_slider_gauge.py) | Extra: slider as a round bar graph | scaling to 0–12, dead zones |

The guide activities are written from the Pi Hut guide's structure, not copied from it. Check them against the guide if anything behaves differently. The two slider extras pick up the guide's hint that the slider was left in "so you can play with it later".

## If the ring doesn't light

1. **Nothing at all:** check the rails still have power: VBUS (pin 40) on red, GND (pin 3) on blue. Then ring pin 2 on red, pin 3 on blue.
2. **Still nothing:** the data wire is on pin 4 (DOUT) instead of pin 1 (DIN). Read the labels on the back of the ring.
3. **A spare LED lights too:** a Day 6 LED is still on GP2.
4. **`ImportError` for `NeoPixel`:** `neopixel` is built into MicroPython. Check the firmware from [Day 1](../day01/README.md) is on the Pico.
5. **Copy-pasted code fails oddly:** retype the line. Pasting from a web page can bring in curly quotes or hidden characters.
6. **Nothing works after all that:** the Pi Hut says the ring may be faulty, and to contact their support.
