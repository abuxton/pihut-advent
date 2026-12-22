# Day 7 – Time to Slide

**Box:** 45 mm slide potentiometer (10 kΩ), slider cap, 3× male-to-male jumper wires
**Guide:** [The Pi Hut – Day 7](https://thepihut.com/blogs/raspberry-pi-tutorials/let-it-glow-maker-advent-calendar-day-7-time-to-slide)

An analogue input: slide it, and the RGB LEDs change colour, brightness or speed.

> **Warning:** Activity 4 flashes, very fast at one end of the slider. It may not be suitable for people with photosensitive epilepsy.

## Lesson

```bash
./let-it-glow/day07/teach.sh --help      # what's covered, modes, keys
./let-it-glow/day07/teach.sh --dry-run   # read it all, run nothing
./let-it-glow/day07/teach.sh             # step by step
```

## Wiring

**Unplug USB before wiring.** **Keep the Day 6 RGB LEDs** (data on GP2 and GP5, 5 V and GND from the rails).

```
slider straddles the two joined breadboards: two legs at the back, one at the front

single front leg ──► GND      (pin 28)
top-left leg     ──► 3V3 OUT  (pin 36)   straight to the Pico, NOT the red rail
top-right leg    ──► GP28/ADC2 (pin 34)
```

- **The red rail is 5 V since Day 6.** The slider must take 3.3 V from pin 36, never from the rail.
- Only GP26, GP27 and GP28 (pins 31, 32 and 34) can read analogue.
- If the response isn't smooth, try swapping the two outer wires (3.3 V and GND). Some readers found the diagram's top legs the other way round.
- **Leave the circuit as it is for Day 8.**

## Making sound

The Pico H has no speaker or buzzer, and nothing in the calendar makes sound. For [`08_theremin.py`](08_theremin.py) you need a **passive piezo buzzer**: GP15 (pin 20) to one leg, GND (pin 18) to the other. A passive buzzer plays whatever frequency the Pico sends it, so the slider can set the pitch. An *active* buzzer only beeps at one fixed pitch.

## Reading the slider

The slider is a voltage divider: its wiper sits somewhere between 0 V and 3.3 V. The Pico's 12-bit ADC measures that, and `read_u16()` scales it to **0–65535**. Expect a little jitter, and ends that don't quite reach 0 or 65535. [`05_calibrated.py`](05_calibrated.py) shows how to smooth that out with averaging and dead zones.

## Scripts

| Script | What it does | New idea |
|---|---|---|
| [`01_read_slider.py`](01_read_slider.py) | Guide: print readings | `ADC`, `read_u16()` |
| [`02_colour_changer.py`](02_colour_changer.py) | Guide: red, amber or green | ranges with `if`/`elif` |
| [`03_fader.py`](03_fader.py) | Guide: slider as dimmer | scaling with `round()` |
| [`04_flash_speed.py`](04_flash_speed.py) | Guide: slider sets flash speed (**fast flashing**) | a reading as a delay |
| [`05_calibrated.py`](05_calibrated.py) | Extra: a dimmer that really turns off | averaging, dead zones |
| [`06_colour_dial.py`](06_colour_dial.py) | Extra: colour dial on both LEDs | colour wheel, `ORDER` |
| [`07_crossfade.py`](07_crossfade.py) | Extra: cross-fade between LEDs | `level` and `255 - level` |
| [`08_theremin.py`](08_theremin.py) | Extra: slider sets a buzzer's pitch (**needs a passive piezo buzzer**) | `PWM` frequency as sound |

The guide activities are written from the Pi Hut guide's structure, not copied from it. Check them against the guide if anything behaves differently.

## If the slider doesn't behave

1. **Always about 65000:** the GND leg (pin 28) isn't connected.
2. **Stuck mid-range or random:** the wiper isn't on GP28 (pin 34).
3. **Jumpy, or not smooth end to end:** swap the 3.3 V and GND wires on the outer legs.
4. **Gets warm:** unplug at once. It's probably on the 5 V rail.

## If an LED goes dark

Fitting the slider means working around the Day 6 LEDs, and they're easy to knock out or put back the wrong way.

1. **One LED dark, the other fine:** that LED is probably in **back to front**, legs 4-3-2-1 instead of 1-2-3-4. The longest leg (2) must be **second from the left**. This happened on Day 7: LED 1 stayed dark until it was turned round.
2. **Confirm with the pin check** in `teach.sh`: a healthy data pin reads 1 with the pull-up and 0 with the pull-down. A pin that reads **0 both times** is tied to ground. That means the LED is back to front, or the data wire shares a row with GND. Pin 3 (GND) is right next to GP2 (pin 4).
3. **Both dark:** the rails have lost power. Check VBUS (pin 40) is on the red rail: it sits right next to pin 36, the slider's 3V3 wire.
4. **The pin check changes when you move the slider:** the slider shares a row with that LED's data wire.

See also [Day 6: If an LED doesn't light](../day06/README.md#if-an-led-doesnt-light).
