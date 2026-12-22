#!/usr/bin/env bash
# Day 10 – ULTRA Blinky: a 15-LED addressable RGB dot strand
#   ./let-it-glow/day10/teach.sh --help      what's covered, modes, keys
#   ./let-it-glow/day10/teach.sh --dry-run   read the whole lesson, run nothing
#   ./let-it-glow/day10/teach.sh             do it, step by step
cd "$(dirname "$0")/../.." || exit 1
. lib/do-nothing.sh

DN_TITLE="Day 10 – ULTRA Blinky"
DN_DESC="Start fresh: a 15-LED addressable RGB dot strand, plus the Day 7 slider back in its old place. Re-use Day 8's code by putting the pin, LED count and colour in variables, then learn range(start, stop, step), the modulo operator %, and how to turn a slider reading into a number of LEDs. Three extras: a candy-cane chase, gentle twinkling fairy lights and a smoother slider. WARNING: several activities have fast flashing or moving lights."
MPR=".venv/bin/python -m mpremote"   # survives the repo folder moving; .venv/bin/mpremote does not
DAY="let-it-glow/day10"

show_and_run() { # file – print the file, then run it on the Pico
  echo "cat $DAY/$1; echo '--- running on the Pico ---'; $MPR run $DAY/$1"
}

dn_steps() {
  guide "https://thepihut.com/blogs/raspberry-pi-tutorials/let-it-glow-maker-advent-calendar-day-10-ultra-blinky"

  # ── Part 1: the theory, with a brew ────────────────────────────────
  explain "What's in box #10" \
"A strand of 15 addressable RGB LEDs on soft wire, each inside a little white blob, with three jumper-ended wires: 5V, data in and GND. There's no data-out wire, so nothing chains after it. It's the Day 8 ring in a floppier shape, and the most Christmassy thing in the calendar so far."

  explain "Same LEDs, same code" \
"The strand works exactly like the ring: NeoPixel(Pin(2), 15) and strand[0] to strand[14]. So Day 8's programs run on it, as long as every 12 becomes 15. Today's first lesson is to stop typing 12 everywhere: put the pin, the LED count and the colour in variables at the top, and change them in one place."

  explain "Colour order" \
"Each LED takes three bytes, but not every strand wants them in the same order. The neopixel module assumes green, red, blue, which suits the ring. The Pi Hut warns some strands are different, and mine was: BLUE, green, red. strand.ORDER says where red, green and blue go on the wire, counting from 0, so mine needs ORDER = (2, 1, 0, 3). The scripts have that line. 00_colour_order.py finds yours: it lights one LED per byte, and you read off the colours."

  explain "Stopping a script: BOOTSEL or Ctrl+C" \
"Most of today's scripts loop forever. Ctrl+C in the terminal stops them, and so does the BOOTSEL button on the Pico itself, which Day 1 showed can be read with rp2.bootsel_button(). Each looping script waits with pause() instead of time.sleep(): it checks the button every 10 ms while it waits, and a press stops the script exactly like Ctrl+C, so the strand is switched off on the way out. Only press BOOTSEL while a script is running: held while you plug the Pico in, it starts the Pico in firmware mode instead."

  # ── Part 2: build the circuit ──────────────────────────────────────
  manual "Unplug the Pico" \
"Disconnect USB before changing anything."

  manual "Start fresh" \
"The guide clears the board today. Take out the ring, the DHT20 sensor and every wire, including the two rail wires from Day 6. Only the Pico stays. Keep the sensor and ring somewhere safe."

  manual "Find the striped wire" \
"One of the strand's three wires has dashes along it. That's 5V, and it matters: get this one wrong and you can damage the strand. The other two (data in, then GND) are stuck together."

  manual "Wire the strand" \
"Put the striped wire in the breadboard on the left, then the other two to its right with a gap in between. Then, with jumper wires:
Striped (5V) -> VBUS (physical pin 40).
Middle (data in) -> GP2 (physical pin 4).
Right (GND) -> GND (physical pin 3)."

  manual "Put the slider back" \
"Same place and pins as Day 7.
Single front leg -> GND (physical pin 28).
Top-left leg -> 3V3 OUT (physical pin 36).
Top-right leg -> GP28 / ADC2 (physical pin 34)."

  manual "Check before you power up" \
"The striped wire goes to pin 40, and nowhere else. The slider takes 3.3 V from pin 36, never 5 V. Nothing else is on the board. Happy? Plug the USB cable back in."

  cmd "Is the Pico there?" \
"mpremote lists the USB serial devices it can see." \
"$MPR connect list"

  # ── Part 3: code ───────────────────────────────────────────────────
  cmd "Find your strand's colour order" \
"ORDER (0, 1, 2, 3) sends the bytes exactly as given, so the first three LEDs each show what your strand does with one byte. Note their colours. ORDER is (where red is, where green is, where blue is, 3), counting from 0: blue, green, red gives (2, 1, 0, 3), the line already in today's scripts. Green, red, blue means delete that line: the default is right for you." \
"$(show_and_run 00_colour_order.py)"

  cmd "Activity 1: strand test" \
"All 15 LEDs red for ten seconds. All red? Carry on. Another colour? Your ORDER line needs changing in every script: go back a step. Some dark? Check the three strand wires." \
"$(show_and_run 01_strand_test.py)"

  cmd "Activity 2: re-using Day 8's bounce (FAST, BOOTSEL or Ctrl+C to stop)" \
"Day 8's bouncing light, with GPIOnumber, LEDcount and mycolour as variables. Every range() uses LEDcount, so the same code runs on the ring by changing two numbers." \
"$(show_and_run 02_bounce_variables.py)"

  cmd "Activity 3: range(start, stop, step) (BOOTSEL or Ctrl+C to stop)" \
"range(255, 10, -1) starts at 255, counts down by 1, and stops before 10. Used as the red value, it fades each LED from bright to dim in turn, so a bright pulse runs down a dim red strand. Set PULSE_WHITE = True for the guide's white version." \
"$(show_and_run 03_pulse.py)"

  cmd "Activity 4: odds and evens" \
"% is modulo: the remainder after dividing. 12 % 5 is 2. Any even number % 2 is 0, so 'if led % 2 == 0' picks out the even LEDs. Evens red, odds green: old-school fairy lights. The guide uses 255; these use 50." \
"$(show_and_run 04_odds_evens.py)"

  cmd "Activity 5: flashing odds and evens (FLASHING, BOOTSEL or Ctrl+C to stop)" \
"The same, inside a while loop, swapping red and green every half a second. The guide writes the for loop out twice; here a paint() function takes the two colours." \
"$(show_and_run 05_flashing_odds_evens.py)"

  cmd "Activity 6: strand slider (BOOTSEL or Ctrl+C to stop)" \
"65535 / 15 = 4369, so dividing the slider reading by 4369 and rounding gives 0 to 15: how many LEDs to light. One loop turns those on, and range(reading, LEDcount, 1) turns the rest off. Set RANDOM = True for the guide's twinkling version (flashing)." \
"$(show_and_run 06_strand_slider.py)"

  cmd "Extra: candy-cane chase (BOOTSEL or Ctrl+C to stop)" \
"Modulo with a moving offset: (led + step) % 4 gives two red, two white, and adding 1 to step each frame marches the stripes along the strand." \
"$(show_and_run 07_candy_cane.py)"

  cmd "Extra: twinkling fairy lights (BOOTSEL or Ctrl+C to stop)" \
"Every LED has its own brightness in a list. Each frame they all fade a little, and now and then a random one sparkles back up in warm white. The one to leave on." \
"$(show_and_run 08_twinkle.py)"

  cmd "Extra: a smoother slider (BOOTSEL or Ctrl+C to stop)" \
"Activity 6 rarely reaches exactly 0 or 15 and twitches between two numbers. This uses Day 7's averaging and dead zones, and colours the strand green, amber, then red as you slide up." \
"$(show_and_run 09_slider_smooth.py)"

  cmd "Turn the strand off" \
"Addressable LEDs keep their last colour. This sends (0, 0, 0) to all fifteen." \
"$MPR exec \"from machine import Pin; from neopixel import NeoPixel; s=NeoPixel(Pin(2), 15); s.fill((0, 0, 0)); s.write(); print('Strand off')\""

  explain "If the strand doesn't light" \
"1) Nothing at all: check the striped wire is on VBUS (pin 40) and the right-hand wire on GND (pin 3).  2) Still nothing: the data wire must be the middle one, on GP2 (pin 4).  3) Wrong colours: run 00_colour_order.py and set strand.ORDER to match.  4) Slider does nothing: it's on GP28 (pin 34), 3.3 V from pin 36, GND on pin 28. If it works backwards, swap the two outer wires.  5) Still nothing: the Pi Hut asks you to contact their support."

  # ── Part 4: save your work ─────────────────────────────────────────
  cmd "Commit today's work" \
"Save Day 10 in git. Check git status first so you know exactly what's going in." \
"git status --short && git add README.md let-it-glow/README.md let-it-glow/day10 && git commit -m 'Day 10: ULTRA blinky'"

  explain "Day 10 recap" \
"A strand of 15 LEDs that runs the same code as the ring, once the pin and count are variables. range() with a start, stop and step, modulo for odds and evens, and maths to turn a slider into a number of LEDs. LEAVE THE CIRCUIT AS IT IS: the guide says tomorrow brings another control component."
}

dn_main "$@"
