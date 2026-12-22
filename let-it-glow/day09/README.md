# Day 9 – Ice Cold Coding

**Box:** DHT20 (AHT20) temperature and humidity sensor, 4× male-to-male jumper wires
**Guide:** [The Pi Hut – Day 9](https://thepihut.com/blogs/raspberry-pi-tutorials/let-it-glow-maker-advent-calendar-day-9-ice-cold-coding)

The first sensor. It talks to the Pico over I2C, needs a library copied onto the Pico, and hands back its readings in a dictionary. The Day 8 ring shows the temperature.

## Lesson

```bash
./let-it-glow/day09/teach.sh --help      # what's covered, modes, keys
./let-it-glow/day09/teach.sh --dry-run   # read it all, run nothing
./let-it-glow/day09/teach.sh             # step by step
```

## Wiring

**Unplug USB before wiring.** **Take out the Day 7 slider** and its three wires. **Keep the Day 8 ring** as it is (data GP2, power from the rails).

```
sensor on the right of the breadboard, grille (waffle side) facing you, legs 1–4 left to right

leg 1  VDD ──► 3V3 OUT (pin 36)   NOT the red rail: that's 5 V
leg 2  SDA ──► GP14    (pin 19)
leg 3  GND ──► GND     (pin 18)
leg 4  SCL ──► GP15    (pin 20)
```

- GP14 and GP15 are I2C1's SDA and SCL. The sensor's address is **0x38**.
- Pins 18, 19 and 20 sit side by side: being one hole out is the most common fault.
- **Leave the circuit as it is for Day 10.**

## The library

The sensor needs [`dht20.py`](https://github.com/flrrth/pico-dht20) from flrrth/pico-dht20, the library the guide uses. The lesson downloads it, pinned to commit `0466c0d`, and copies it to the Pico with `mpremote cp`. It's GPL-3.0, so it's git-ignored rather than committed here. By hand:

```bash
curl -fsSL -o let-it-glow/day09/dht20.py https://raw.githubusercontent.com/flrrth/pico-dht20/0466c0d2638b4406504c6082dd1d89d4c066cc14/dht20/dht20.py
.venv/bin/python -m mpremote cp let-it-glow/day09/dht20.py :dht20.py + ls
```

**The library has changed since the guide was written.** In June 2026 it gained datasheet fixes (no stray `0x71` write, a looser ready check, an 80 ms wait, a proper CRC) and a new interface. The scripts here use the new one:

| Guide (2023 library) | Here (current library) |
|---|---|
| `DHT20(0x38, i2c1)` | `DHT20(i2c1)` |
| `dht20.measurements` | `dht20.measure()` |

The result is the same dictionary: `t`, `t_adc`, `rh`, `rh_adc`, `crc_ok`.

## Scripts

| Script | What it does | New idea |
|---|---|---|
| [`01_i2c_scan.py`](01_i2c_scan.py) | Extra: find the sensor on the bus | `I2C(1, ...)`, `scan()`, addresses |
| [`02_dictionary.py`](02_dictionary.py) | Extra: the guide's dictionary primer, runnable | keys, values, `for key in` |
| [`03_raw_readings.py`](03_raw_readings.py) | Guide 1: everything the sensor returns | importing a library, `measure()` |
| [`04_readable.py`](04_readable.py) | Guide 2: tidy temperature and humidity | `round()`, f-strings |
| [`05_temperature_ring.py`](05_temperature_ring.py) | Guide 3: temperature as an LED on the ring | a dictionary as a lookup, `not in` |
| [`06_colour_thermometer.py`](06_colour_thermometer.py) | Extra: ring blends blue to red | clamping with `min()`/`max()` |
| [`07_humidity_gauge.py`](07_humidity_gauge.py) | Extra: humidity as a round bar graph | scaling to 0–12 |
| [`08_min_max.py`](08_min_max.py) | Extra: coldest, warmest and now | remembering values between loops |

The guide activities are written from the Pi Hut guide's structure, not copied from it. Check them against the guide if anything behaves differently. Activity 3 maps 14–25 °C to LEDs 0–11 with 20 °C at the top (LED 6): if your room is warmer or colder, re-centre the dictionary.

## If the sensor doesn't answer

1. **`01_i2c_scan.py` finds nothing, or `OSError: [Errno 110] ETIMEDOUT` / `[Errno 5] EIO`:** it's the wiring. Unplug, check legs 2 and 4 are on pins 19 and 20, and that the grille faces you (backwards swaps power and data).
2. **`ImportError: no module named 'dht20'`:** the library isn't on the Pico. Copy it again and check `ls` lists it.
3. **`TypeError` from `DHT20()`, or no attribute `measurements`:** guide code meeting the newer library. Use `DHT20(i2c)` and `measure()`.
4. **Worked, then stopped:** unplug the Pico for a few seconds and reconnect.
5. **Still nothing:** the Pi Hut asks you to contact their support.
