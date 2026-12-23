# Day 12 – Dazzling Displays

**Box:** 16×2 LCD with an I2C backpack, 4× male-to-female jumper wires
**Guide:** [The Pi Hut – Day 12](https://thepihut.com/blogs/raspberry-pi-tutorials/let-it-glow-maker-advent-calendar-day-12-dazzling-displays)

The last box. Two rows of sixteen characters, on the same two I2C wires as the Day 9 temperature sensor. The Day 10 strand stays; the keypad and block LED come out.

## Lesson

```bash
./let-it-glow/day12/teach.sh --help      # what's covered, modes, keys
./let-it-glow/day12/teach.sh --dry-run   # read it all, run nothing
./let-it-glow/day12/teach.sh             # step by step
```

## Wiring

**Unplug USB before wiring.** **Keep the strand** from Day 10. **Take out the keypad and block LED** from Day 11.

```
LCD backpack (female ends on the backpack)

GND ──► GND     (pin 38)
VCC ──► VBUS    (pin 40)   5 V, next to the strand's wire
SDA ──► GP14    (pin 19)
SCL ──► GP15    (pin 20)

temperature sensor (back from Day 9, top left, waffle side facing you)

1  VDD ──► 3V3 OUT (pin 36)   NOT VBUS
2  SDA ──► GP14    (pin 19)   same lane as the LCD's SDA
3  GND ──► GND     (pin 18)
4  SCL ──► GP15    (pin 20)   same lane as the LCD's SCL

strand (unchanged from Day 10)

striped  5V   ──► VBUS (pin 40)
middle   DIN  ──► GP2  (pin 4)
right    GND  ──► GND  (pin 3)
```

- **The LCD takes 5 V and the sensor 3.3 V.** Swap them and you'll have a bad day.
- Two devices share SDA and SCL because each has its own address: LCD 0x27 (some backpacks are 0x3F), sensor 0x38. Run [`00_i2c_scan.py`](00_i2c_scan.py) to check.
- **Contrast:** the blue screw on the backpack. Blank screen or a row of white blocks means turn it, slowly, usually clockwise. It stops at both ends; don't force it.
- **Backlight:** the black jumper on the backpack's two pins must be fitted.

## Libraries

Three files go on the Pico. None are committed (each folder's `.gitignore` keeps them out); the lesson downloads pinned copies and `mpremote cp`s them across.

| File | From | Licence |
|---|---|---|
| `lcd_api.py`, `pico_i2c_lcd.py` | [T-622/RPI-PICO-I2C-LCD](https://github.com/T-622/RPI-PICO-I2C-LCD) @ `fe0ff65` | MIT |
| `dht20.py` | [flrrth/pico-dht20](https://github.com/flrrth/pico-dht20) @ `0466c0d`, as [Day 9](../day09/README.md) | GPL-3.0 |

The guide's sensor code is for an older `dht20` library. With this one, use `DHT20(i2c)` (not `DHT20(0x38, i2c)`) and `dht20.measure()` (not `dht20.measurements`), as on Day 9.

## The LCD in five calls

```python
i2c = I2C(1, sda=Pin(14), scl=Pin(15), freq=400000)
lcd = I2cLcd(i2c, 0x27, 2, 16)   # address, rows, columns

lcd.clear()          # wipe the screen, cursor to the top left
lcd.move_to(7, 0)    # column 7, row 0 (both count from 0)
lcd.putstr("Hi")     # write from the cursor
```

Writing doesn't rub out what's there. Write `9.9` where `10.1` was and you get `9.91`. There are two fixes: `clear()` first (activity 3: it flickers), or write at a **fixed width**, so every value covers the last one (activity 4 on). These scripts use the second:

```python
lcd.putstr("{:5.1f}".format(21.4))   # " 21.4": always 5 characters, spaces in front
```

The guide uses one `I2C` object for the LCD and another for the sensor on the same pins. These scripts make one and share it, because it's one bus.

## Stopping a script

As on Days 10 and 11: **Ctrl+C** or the Pico's **BOOTSEL** button. Every looping script clears the screen (and turns the strand off) on the way out.

## Scripts

| Script | What it does | New idea |
|---|---|---|
| [`00_i2c_scan.py`](00_i2c_scan.py) | Extra: name everything on the I2C bus | two devices, one bus |
| [`01_hello.py`](01_hello.py) | Guide 1: "Hello, World!", and set the contrast | `I2cLcd`, `putstr()` |
| [`02_everything.py`](02_everything.py) | Guide 2: a tour of the library | `move_to()`, backlight, cursors |
| [`03_counter.py`](03_counter.py) | Guide 3: a counter that flickers | `clear()` |
| [`04_better_counter.py`](04_better_counter.py) | Guide 4: a counter that doesn't | write only what changes |
| [`05_environment.py`](05_environment.py) | Guide 5: live temperature and humidity | fixed-width `format()` |
| [`06_high_low.py`](06_high_low.py) | Guide 6: current, lowest and highest | tracking a min and max |
| [`07_strand_colours.py`](07_strand_colours.py) | Guide 7: the LCD names the strand's colour | a list to fix a dictionary's order |
| [`08_random_colour.py`](08_random_colour.py) | Guide 8: random colours and their RGB values | `random.randint()` |
| [`09_scrolling.py`](09_scrolling.py) | Guide 9: scrolling text | slices: `text[:16]`, `text[1:] + text[0]` |
| [`10_custom_chars.py`](10_custom_chars.py) | Extra: trees, snow and presents you draw yourself | `custom_char()`, `chr()` |
| [`11_christmas_countdown.py`](11_christmas_countdown.py) | Extra: days, hours, minutes and seconds to Christmas | `mpremote rtc --set`, `time.mktime()`, `divmod()` |

The guide activities are written from the Pi Hut guide's structure, not copied from it. Check them against the guide if anything behaves differently. Strand colours are 50 or less, as on Day 10; activity 8 shows the full 0–255 values on the screen and sends a fifth of each to the strand.

## The countdown needs the date

The Pico's clock starts at 1 January 2021 every time it powers up. The lesson runs `mpremote rtc --set` first, which copies your computer's date and time across. Run the script without it and the screen says `Clock not set`.

## If the screen does nothing

1. **Backlight on, no text, or a row of white blocks:** contrast. Run activity 1 and turn the blue screw slowly.
2. **No backlight:** the black jumper on the backpack, and VCC on VBUS (pin 40), not 3V3.
3. **`OSError: [Errno 5] EIO` or `ETIMEDOUT`:** wiring. SDA is pin 19, SCL pin 20, not swapped. Run the scan: if only the LCD is missing, check its four wires; if both are, take the sensor out and try again, because a sensor in backwards can upset the whole bus.
4. **`ImportError: no module named 'pico_i2c_lcd'`:** the library isn't on the Pico. Run the copy step again.
5. **Old digits left behind:** something wrote a shorter value without clearing. Use a fixed width.
6. **It worked, then stopped:** unplug the Pico for a few seconds and plug it back in.
