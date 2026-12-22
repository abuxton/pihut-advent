# Day 2 – Lighting LEDs

**Box:** 15 mm diffused red "blocky" LED, 100 Ω resistor, 2× male-to-male jumper wires
**Guide:** [The Pi Hut – Day 2](https://thepihut.com/blogs/raspberry-pi-tutorials/let-it-glow-maker-advent-calendar-day-2-lighting-leds)

Your first real circuit: an LED and a resistor driven from GP14.

## Lesson

```bash
./let-it-glow/day02/teach.sh --help      # what's covered, modes, keys
./let-it-glow/day02/teach.sh --dry-run   # read it all, run nothing
./let-it-glow/day02/teach.sh             # step by step
```

## Wiring

**Unplug USB before wiring.**

```
GP14 (pin 19) ──► 100 Ω resistor ──► LED anode (+, text side)
                                     LED cathode (–) ──► GND (pin 18)
```

- The blocky LED's legs are the same length. The **anode (+)** is the leg on the side with the text.
- The resistor shares a breadboard lane with the anode. Either way round is fine.
- Each 5-hole lane is connected inside, but not across the centre gap.
- In code you use the **GP number** (`Pin(14)`), not the physical pin number (19). See [pico.pinout.xyz](https://pico.pinout.xyz).
- **Leave the circuit in place for Day 3.**

## Why 100 Ω?

Ohm's law: I = V / R. The pin gives 3.3 V and a red LED drops about 2 V, so (3.3 − 2.0) / 100 ≈ **13 mA**. A bigger resistor means less current and a dimmer LED.

## Scripts

| Script | What it does | New idea |
|---|---|---|
| [`01_light_led.py`](01_light_led.py) | Guide: turn the LED on | `Pin(14, Pin.OUT)`, `value(1)` |
| [`02_both_leds.py`](02_both_leds.py) | Guide: onboard + block LED together | several pins at once |
| [`03_flash_basic.py`](03_flash_basic.py) | Guide: flash twice, step by step | `import time`, `time.sleep()` |
| [`04_flash_loop.py`](04_flash_loop.py) | Guide: flash forever | `while True:`, indentation, comments |
| [`05_flash_count.py`](05_flash_count.py) | Guide: flash 10 times | `for i in range(10):` |
| [`06_sos.py`](06_sos.py) | Extra: Morse code (edit `MESSAGE`) | dictionaries, functions |
| [`07_fade.py`](07_fade.py) | Extra: fade the LED | PWM, `try`/`except KeyboardInterrupt` |

The guide activities are written from the Pi Hut guide's structure, not copied from it. Check them against the guide if anything behaves differently.

## If the LED doesn't light

1. It's backwards. Turn it round.
2. A leg or jumper is in the wrong lane.
3. Wrong Pico pin. Count again: pin 19 is GP14, pin 18 is GND.
4. A leg isn't pushed fully into the breadboard.
