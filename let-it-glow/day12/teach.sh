#!/usr/bin/env bash
# Day 12 – Dazzling Displays: a 16x2 LCD on I2C, the last box
#   ./let-it-glow/day12/teach.sh --help      what's covered, modes, keys
#   ./let-it-glow/day12/teach.sh --dry-run   read the whole lesson, run nothing
#   ./let-it-glow/day12/teach.sh             do it, step by step
cd "$(dirname "$0")/../.." || exit 1
. lib/do-nothing.sh

DN_TITLE="Day 12 – Dazzling Displays"
DN_DESC="The last box: a 16x2 LCD with an I2C backpack. It shares the I2C bus with the Day 9 temperature sensor, and the Day 10 strand stays. Install the LCD library, set the contrast, write text, move the cursor, count without flicker, show live temperature and humidity, name the strand's colour, find random colours and scroll a message. Two extras: your own characters (trees, snow, presents) and a countdown to Christmas."
MPR=".venv/bin/python -m mpremote"   # survives the repo folder moving; .venv/bin/mpremote does not
DAY="let-it-glow/day12"
LCD_SHA="fe0ff65c0984fbd93b7e887c5c03f8b4caadf76d"   # T-622/RPI-PICO-I2C-LCD, pinned
LCD_URL="https://raw.githubusercontent.com/T-622/RPI-PICO-I2C-LCD/$LCD_SHA"
DHT_SHA="0466c0d2638b4406504c6082dd1d89d4c066cc14"   # flrrth/pico-dht20, pinned (as Day 9)
DHT_URL="https://raw.githubusercontent.com/flrrth/pico-dht20/$DHT_SHA/dht20/dht20.py"

show_and_run() { # file – print the file, then run it on the Pico
  echo "cat $DAY/$1; echo '--- running on the Pico ---'; $MPR run $DAY/$1"
}

dn_steps() {
  guide "https://thepihut.com/blogs/raspberry-pi-tutorials/let-it-glow-maker-advent-calendar-day-12-dazzling-displays"

  # ── Part 1: the theory, with a brew ────────────────────────────────
  explain "What's in box #12" \
"A 16x2 LCD: two rows of sixteen characters, with a little board soldered on the back (the I2C backpack), and four male-to-female jumper wires. On the backpack: a blue screw that sets the contrast, and a black jumper on two pins that turns the backlight on."

  explain "Why the backpack?" \
"The LCD on its own wants about ten wires. The backpack is an I2C chip that takes Day 9's two wires, SDA and SCL, and drives all ten for you. Its address is 0x27 (some are 0x3F). The temperature sensor is 0x38, so both can share GP14 and GP15: each only answers to its own name."

  explain "A library again" \
"Like the sensor on Day 9, someone has already written the LCD code: two files, lcd_api.py (what to say to the LCD) and pico_i2c_lcd.py (how to say it over I2C). They're T-622/RPI-PICO-I2C-LCD, MIT licensed, the ones the guide uses. The lesson downloads a pinned copy and copies it onto the Pico, as on Day 9. Then: lcd = I2cLcd(i2c, 0x27, 2, 16), and lcd.putstr('Hi')."

  explain "Rows, columns and move_to" \
"move_to(column, row) puts the cursor somewhere, counting from 0: columns 0 to 15, rows 0 and 1. putstr() writes from there. Write past column 15 and it wraps onto the next row. Writing doesn't wipe what was there first, so a shorter number leaves the end of the old one behind. That's today's main lesson: clear() the screen, or write everything at a fixed width."

  explain "Stopping a script: BOOTSEL or Ctrl+C" \
"As on Days 10 and 11, the looping scripts stop with Ctrl+C or the BOOTSEL button on the Pico, and clear the screen on the way out."

  # ── Part 2: build the circuit ──────────────────────────────────────
  manual "Unplug the Pico" \
"Disconnect USB before changing anything."

  manual "Keypad and block LED out, strand stays" \
"Take out the Day 11 keypad, its header and wires, and the block LED with its resistor and wires. Leave the strand exactly where it is: striped wire to VBUS (pin 40), middle to GP2 (pin 4), right to GND (pin 3)."

  manual "Sensor back in" \
"The Day 9 temperature sensor goes top left of the breadboard, waffle side facing you. Legs left to right:
1 -> 3V3 OUT (physical pin 36). NOT VBUS.
2 -> GP14 (physical pin 19).
3 -> GND (physical pin 18).
4 -> GP15 (physical pin 20)."

  manual "Wire the LCD" \
"Female ends on the backpack's four pins, male ends in the breadboard:
GND -> GND (physical pin 38).
VCC -> VBUS (physical pin 40), next to the strand's wire: the LCD needs 5 V.
SDA -> GP14 (physical pin 19), the same lane as sensor leg 2.
SCL -> GP15 (physical pin 20), the same lane as sensor leg 4.
Check the black backlight jumper is on its two pins at the end of the backpack."

  manual "Check before you power up" \
"Sensor leg 1 is on 3V3 (pin 36), not VBUS. LCD VCC is on VBUS (pin 40). SDA and SCL aren't swapped. Happy? Plug the USB cable back in: the backlight should come on, maybe with a row of white blocks."

  cmd "Is the Pico there?" \
"mpremote lists the USB serial devices it can see." \
"$MPR connect list"

  cmd "Who's on the bus?" \
"Scan I2C1 and name what answers. Expect 0x27 (LCD) and 0x38 (sensor). Only one of them? The script says which to check. If your LCD is 0x3F, change 0x27 to 0x3F in every script." \
"$(show_and_run 00_i2c_scan.py)"

  # ── Part 3: libraries ──────────────────────────────────────────────
  cmd "Download the LCD library" \
"Fetch lcd_api.py and pico_i2c_lcd.py from T-622/RPI-PICO-I2C-LCD, pinned to a known commit. They're ignored by git, like Day 9's dht20.py. The sensor library comes from Day 9's folder, or is downloaded again if it isn't there." \
"curl -fsSL -o $DAY/lcd_api.py $LCD_URL/lcd_api.py && curl -fsSL -o $DAY/pico_i2c_lcd.py $LCD_URL/pico_i2c_lcd.py && { [ -f let-it-glow/day09/dht20.py ] && cp let-it-glow/day09/dht20.py $DAY/dht20.py || curl -fsSL -o $DAY/dht20.py $DHT_URL; } && ls $DAY/*.py | grep -E 'lcd|dht'"

  cmd "Copy the libraries onto the Pico" \
"The guide uses Thonny's Save as. mpremote cp does the same: ':' means 'on the Pico'. dht20.py may already be there from Day 9; copying it again does no harm." \
"$MPR cp $DAY/lcd_api.py :lcd_api.py + cp $DAY/pico_i2c_lcd.py :pico_i2c_lcd.py + cp $DAY/dht20.py :dht20.py + ls"

  # ── Part 4: code ───────────────────────────────────────────────────
  cmd "Activity 1: Hello, World!" \
"One I2C bus, one I2cLcd, one putstr. Blank screen or white blocks? Turn the blue contrast screw on the back a little at a time (usually clockwise) with the script's text still there. It's delicate and stops at both ends: don't force it. No light at all: the backlight jumper." \
"$(show_and_run 01_hello.py)"

  cmd "Activity 2: the everything script (about 40 seconds)" \
"A tour of the library: two rows with move_to(0, 1), numbers through str(), the backlight off and on, a cursor, a blinking cursor, and what happens to text longer than 16 characters." \
"$(show_and_run 02_everything.py)"

  cmd "Activity 3: a basic counter (BOOTSEL or Ctrl+C to stop)" \
"clear(), write 'Count: ' and the number, wait a second. Watch closely: it flickers, because clear() blanks the whole screen every time." \
"$(show_and_run 03_counter.py)"

  cmd "Activity 4: a better counter (BOOTSEL or Ctrl+C to stop)" \
"'Count: ' is written once. Each second, move_to(7, 0) and write just the number over the old one. No clear, no flicker." \
"$(show_and_run 04_better_counter.py)"

  cmd "Activity 5: temperature and humidity (BOOTSEL or Ctrl+C to stop)" \
"Labels once, numbers every 5 seconds. The guide warns that 10.1 dropping to 9.9 leaves a stray digit. '{:5.1f}'.format() makes every number 5 characters wide, with spaces in front, so the old one is always covered. Uses the newer dht20 library, as on Day 9: DHT20(i2c) and measure()." \
"$(show_and_run 05_environment.py)"

  cmd "Activity 6: lowest and highest (BOOTSEL or Ctrl+C to stop)" \
"The first reading starts as both low and high. Each new one is checked with < and >, and only a new record is rewritten. Breathe on the sensor to push the high up." \
"$(show_and_run 06_high_low.py)"

  cmd "Activity 7: name that colour (BOOTSEL or Ctrl+C to stop)" \
"A dictionary from colour names to colours. The guide notes a dictionary doesn't promise an order, so this loops over a list of names and looks each one up. The strand shows it, the LCD names it." \
"$(show_and_run 07_strand_colours.py)"

  cmd "Activity 8: random colour finder (BOOTSEL or Ctrl+C to stop)" \
"Three random numbers, 0 to 255, every 5 seconds. The LCD shows the R, G and B values; the strand shows the colour at a fifth of the brightness so it doesn't blind you. They also print, so you can copy one you like." \
"$(show_and_run 08_random_colour.py)"

  cmd "Activity 9: scrolling text (BOOTSEL or Ctrl+C to stop)" \
"Show the first 16 characters, text[:16]. Move the first character to the end, text[1:] + text[0], and show it again. Repeat and it slides left; 16 spaces on the end leave a gap before it comes round." \
"$(show_and_run 09_scrolling.py)"

  cmd "Extra: draw your own characters (BOOTSEL or Ctrl+C to stop)" \
"Every character is a 5x8 grid of dots. custom_char(slot, rows) stores one of your own in slots 0 to 7: 8 numbers, one per row, where each 1 in 0b00100 is a lit dot. Then chr(0) prints it. A tree, a snowflake and a present, falling snow on the bottom row and a twinkling strand." \
"$(show_and_run 10_custom_chars.py)"

  cmd "Extra: the Christmas countdown (BOOTSEL or Ctrl+C to stop)" \
"The Pico's clock starts at 2021 every power-up. mpremote rtc --set copies your computer's time onto it first. Then time.mktime() turns Christmas into seconds, and divmod() splits what's left into days, hours, minutes and seconds, rewritten at a fixed width every second. Candy cane on the strand, rainbow on the day." \
"$MPR rtc --set + rtc && cat $DAY/11_christmas_countdown.py; echo '--- running on the Pico ---'; $MPR run $DAY/11_christmas_countdown.py"

  cmd "Turn everything off" \
"The strand keeps its last colour and the LCD keeps its text and backlight. This clears both." \
"$MPR exec \"from machine import Pin, I2C; from neopixel import NeoPixel; from pico_i2c_lcd import I2cLcd; s=NeoPixel(Pin(2), 15); s.fill((0, 0, 0)); s.write(); l=I2cLcd(I2C(1, sda=Pin(14), scl=Pin(15)), 0x27, 2, 16); l.clear(); l.backlight_off(); print('All off')\""

  explain "If the screen does nothing" \
"1) Backlight on, no text, or a row of white blocks: the contrast. Run activity 1 and turn the blue screw slowly.  2) No backlight: the black jumper on the backpack, and VCC on VBUS (pin 40), not 3V3.  3) OSError EIO or ETIMEDOUT: the wiring. SDA on pin 19, SCL on pin 20, not swapped. Run the scan. If only the LCD is missing, check its four wires; if both are, unplug the sensor and try again: a backwards sensor can upset the whole bus.  4) ImportError: no module named 'pico_i2c_lcd': run the copy step again.  5) Gibberish, or old digits left over: something wrote without clearing. Fixed widths fix it.  6) It worked, then stopped: unplug the Pico for a few seconds."

  # ── Part 5: save your work ─────────────────────────────────────────
  cmd "Commit today's work" \
"Save Day 12 in git. Check git status first so you know exactly what's going in. The library files are ignored, so they stay out." \
"git status --short && git add README.md let-it-glow/README.md let-it-glow/day12 && git commit -m 'Day 12: dazzling displays'"

  explain "Day 12 recap, and that's the calendar" \
"An LCD on two I2C wires, sharing the bus with the sensor because each has its own address. putstr, move_to, clear, and the real lesson: overwrite at a fixed width and nothing flickers or gets left behind. Then your own characters and a clock. Twelve boxes: an LED, buttons, a bar graph, DIP switches, RGB LEDs, a slider, a ring, a sensor, a strand, a keypad and a screen. Merry Christmas."
}

dn_main "$@"
