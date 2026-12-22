#!/usr/bin/env bash
# Day 9 – Ice Cold Coding: a DHT20 temperature and humidity sensor on I2C
#   ./let-it-glow/day09/teach.sh --help      what's covered, modes, keys
#   ./let-it-glow/day09/teach.sh --dry-run   read the whole lesson, run nothing
#   ./let-it-glow/day09/teach.sh             do it, step by step
cd "$(dirname "$0")/../.." || exit 1
. lib/do-nothing.sh

DN_TITLE="Day 9 – Ice Cold Coding"
DN_DESC="Swap the Day 7 slider for a DHT20 temperature and humidity sensor. Learn what I2C is, scan the bus for the sensor's address, install a library on the Pico, and read the results from a Python dictionary. Then show the temperature on the Day 8 ring. Three extras: a colour thermometer, a humidity gauge and a min/max ring."
MPR=".venv/bin/python -m mpremote"   # survives the repo folder moving; .venv/bin/mpremote does not
DAY="let-it-glow/day09"
LIB_SHA="0466c0d2638b4406504c6082dd1d89d4c066cc14"   # flrrth/pico-dht20, pinned
LIB_URL="https://raw.githubusercontent.com/flrrth/pico-dht20/$LIB_SHA/dht20/dht20.py"

show_and_run() { # file – print the file, then run it on the Pico
  echo "cat $DAY/$1; echo '--- running on the Pico ---'; $MPR run $DAY/$1"
}

dn_steps() {
  guide "https://thepihut.com/blogs/raspberry-pi-tutorials/let-it-glow-maker-advent-calendar-day-9-ice-cold-coding"

  # ── Part 1: the theory, with a brew ────────────────────────────────
  explain "What's in box #9" \
"A DHT20 (also sold as AHT20) temperature and humidity sensor, and four male-to-male jumper wires. It's the first box that measures something rather than lighting up. The ring stays, to show what it measures."

  explain "I2C: two wires, many devices" \
"The sensor talks to the Pico over I2C. One wire carries the data (SDA) and one carries a clock (SCL) that keeps both ends in step. Every device on the bus has an address, and the DHT20's is 0x38. The Pico has two I2C buses; today uses I2C1 on GP14 (SDA) and GP15 (SCL)."

  explain "Libraries" \
"The DHT20 needs a precise conversation: send these bytes, wait 80 ms, read seven bytes, check them, do some maths. Someone has written that once, as a library file, dht20.py. Copy it onto the Pico and your code just says 'from dht20 import DHT20'. The lesson downloads a pinned copy of flrrth/pico-dht20, the library the guide uses. It has been updated since 2023, so two lines differ from the guide: DHT20(i2c) instead of DHT20(0x38, i2c), and dht20.measure() instead of dht20.measurements."

  explain "Dictionaries" \
"The library hands back its results in a dictionary: values found by name, not by position. measurements['t'] is the temperature and measurements['rh'] the humidity. A list makes you remember that the temperature is item 0; a dictionary just lets you ask for it."

  # ── Part 2: build the circuit ──────────────────────────────────────
  manual "Unplug the Pico" \
"Disconnect USB before changing anything."

  manual "Take out the slider" \
"Remove the Day 7 slide potentiometer and its three wires (pins 28, 34 and 36). KEEP the ring exactly as it was on Day 8: data on GP2, power from the rails."

  manual "Place the sensor" \
"Push the sensor's four legs into the right-hand side of the breadboard, grille (the waffle pattern) facing you. Its legs, left to right, are 1 to 4: VDD, SDA, GND, SCL."

  manual "Wire the sensor" \
"Leg 1 (VDD) -> 3V3 OUT (physical pin 36). NOT the red rail: that's 5 V.
Leg 2 (SDA) -> GP14 (physical pin 19).
Leg 3 (GND) -> GND (physical pin 18).
Leg 4 (SCL) -> GP15 (physical pin 20)."

  manual "Check before you power up" \
"Trace all four sensor wires. Pins 18, 19 and 20 are side by side at the bottom left of the Pico, so it's easy to be one hole out. Leg 1 goes to pin 36, the Pico's 3.3 V, never the red rail. The ring still has its three wires. Happy? Plug the USB cable back in."

  cmd "Is the Pico there?" \
"mpremote lists the USB serial devices it can see." \
"$MPR connect list"

  cmd "Is the sensor there? Scan the I2C bus" \
"Ask every address on I2C1 to answer. Expect 'DHT20 found at 0x38'. An empty list means a wiring problem: unplug and check again before going on." \
"$(show_and_run 01_i2c_scan.py)"

  # ── Part 3: the library ────────────────────────────────────────────
  cmd "Download the DHT20 library" \
"Fetch dht20.py from flrrth/pico-dht20, pinned to a known commit so it can't change under you. It's GPL-3.0 licensed, so it lives in let-it-glow/day09/dht20.py, ignored by git, rather than in this repo." \
"curl -fsSL -o $DAY/dht20.py $LIB_URL && head -5 $DAY/dht20.py"

  cmd "Copy it onto the Pico" \
"The guide does this with Thonny's 'Save as… Raspberry Pi Pico'. mpremote cp does the same: the ':' means 'on the Pico'. ls then shows it there. Scripts you run with mpremote run can now import it." \
"$MPR cp $DAY/dht20.py :dht20.py + ls"

  # ── Part 4: code ───────────────────────────────────────────────────
  cmd "Dictionaries, before the sensor" \
"No hardware involved. The same song as a list and as a dictionary: song['year'] is easier to read than song_list[2]. Then change a value, add a key and loop over the keys." \
"$(show_and_run 02_dictionary.py)"

  cmd "Activity 1: raw readings (Ctrl+C to stop)" \
"measure() returns a dictionary, and this prints all five values every five seconds: temperature, its raw ADC number, humidity, its raw number, and crc_ok, which says the data arrived intact." \
"$(show_and_run 03_raw_readings.py)"

  cmd "Activity 2: readable readings (Ctrl+C to stop)" \
"round() trims to one decimal place, and an f-string, f\"...{value}...\", puts the values inside the text. Breathe gently on the sensor and watch the humidity jump." \
"$(show_and_run 04_readable.py)"

  cmd "Activity 3: temperature on the ring (Ctrl+C to stop)" \
"A dictionary turns a whole-degree temperature into an LED: 14°C is LED 0, 20°C is LED 6 at the top, 25°C is LED 11. 'not in' catches temperatures with no LED. Note the temperature Activity 2 showed: if your room isn't around 20°C, edit the dictionary to centre it. A warm finger near the sensor moves the light." \
"$(show_and_run 05_temperature_ring.py)"

  cmd "Extra: colour thermometer (Ctrl+C to stop)" \
"The whole ring blends from blue at 15°C to red at 25°C, using the exact reading so it shifts smoothly. min() and max() keep the mix between 0 and 1." \
"$(show_and_run 06_colour_thermometer.py)"

  cmd "Extra: humidity gauge (Ctrl+C to stop)" \
"Day 8's round bar graph again, now 0 to 100% humidity over 12 LEDs. Breathe on the sensor and watch it climb, then slowly fall back." \
"$(show_and_run 07_humidity_gauge.py)"

  cmd "Extra: lowest, highest and now (Ctrl+C to stop)" \
"The ring remembers: blue is the coldest so far, amber the warmest, red is now. The LED is worked out with a sum instead of a dictionary, and clamped so it can't fall off the ring." \
"$(show_and_run 08_min_max.py)"

  cmd "Turn the ring off" \
"Addressable LEDs keep their last colour. This sends (0, 0, 0) to all twelve." \
"$MPR exec \"from machine import Pin; from neopixel import NeoPixel; r=NeoPixel(Pin(2), 12); r.fill((0, 0, 0)); r.write(); print('Ring off')\""

  explain "If the sensor doesn't answer" \
"1) Scan finds nothing, or OSError ETIMEDOUT / EIO: almost always the wiring. Check legs 2 and 4 are on pins 19 and 20, not one hole out, and that the grille faces you (backwards swaps power and data).  2) ImportError: no module named 'dht20': the library isn't on the Pico. Run the copy step again and check ls shows dht20.py.  3) TypeError about DHT20() arguments, or no attribute 'measurements': that's guide code with the newer library. Use DHT20(i2c) and measure().  4) It worked then stopped: unplug the Pico for a few seconds and plug it back in.  5) Still nothing: the Pi Hut asks you to contact their support."

  # ── Part 5: save your work ─────────────────────────────────────────
  cmd "Commit today's work" \
"Save Day 9 in git. Check git status first so you know exactly what's going in. dht20.py is ignored, so it stays out." \
"git status --short && git add README.md let-it-glow/README.md let-it-glow/day09 && git commit -m 'Day 9: ice cold coding'"

  explain "Day 9 recap" \
"Your first sensor. Two wires of I2C, one address, a library copied onto the Pico, and a dictionary of results you look up by name. Then a dictionary of your own to turn a temperature into an LED. LEAVE THE CIRCUIT AS IT IS: tomorrow's box has more lights."
}

dn_main "$@"
