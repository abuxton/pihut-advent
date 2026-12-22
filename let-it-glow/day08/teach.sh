#!/usr/bin/env bash
# Day 8 – Rainbow Ring: twelve addressable RGB LEDs on one data wire
#   ./let-it-glow/day08/teach.sh --help      what's covered, modes, keys
#   ./let-it-glow/day08/teach.sh --dry-run   read the whole lesson, run nothing
#   ./let-it-glow/day08/teach.sh             do it, step by step
cd "$(dirname "$0")/../.." || exit 1
. lib/do-nothing.sh

DN_TITLE="Day 8 – Rainbow Ring"
DN_DESC="Swap the two Day 6 LEDs for a ring of 12 addressable RGB LEDs on one data pin. Learn how to address each LED by its index (0 to 11), set several before one write(), and drive patterns with lists, for loops, while loops, range() and reversed(), and random. Three extras: a turning rainbow, and two that use the Day 7 slider: spin speed, and a round bar graph. WARNING: several activities have fast flashing or moving lights."
MPR=".venv/bin/python -m mpremote"   # survives the repo folder moving; .venv/bin/mpremote does not
DAY="let-it-glow/day08"

show_and_run() { # file – print the file, then run it on the Pico
  echo "cat $DAY/$1; echo '--- running on the Pico ---'; $MPR run $DAY/$1"
}

dn_steps() {
  guide "https://thepihut.com/blogs/raspberry-pi-tutorials/let-it-glow-maker-advent-calendar-day-8-rainbow-ring"

  # ── Part 1: the theory, with a brew ────────────────────────────────
  explain "What's in box #8" \
"A ring of 12 addressable RGB LEDs and three male-to-male jumper wires. It's the same idea as the Day 6 LEDs, but twelve of them chained together on one circuit board, so one data wire controls all twelve."

  explain "One wire, twelve LEDs" \
"Each LED reads the colour meant for it and passes the rest along to the next LED. So the Pico sends twelve colours down GP2, one after another, and every LED ends up with its own. In code, NeoPixel(Pin(2), 12) says 'twelve LEDs on GP2', and ring[0] to ring[11] are the individual LEDs. Counting starts at 0, so the twelfth LED is ring[11]."

  explain "Colours, and how bright" \
"Unlike the Day 6 LEDs, the ring is the common type the neopixel module expects, so colours are plain R, G, B: (10, 0, 0) is red. No swapping. The ring is VERY bright: the guide keeps most numbers around 10 out of 255. Twelve LEDs at full white also take a lot of current from USB, so keep it low."

  # ── Part 2: build the circuit ──────────────────────────────────────
  manual "Unplug the Pico" \
"Disconnect USB before changing anything."

  manual "Take out the Day 6 LEDs" \
"Remove both RGB LEDs and their data wires (to GP2 and GP5). The ring uses GP2, so LED 1 would otherwise copy the ring's first LED. KEEP the rail wires: VBUS (pin 40) to the red rail and GND (pin 3) to the blue rail. KEEP the Day 7 slider and its three wires."

  manual "Place the ring" \
"Push the ring's four pins into the top-right corner of the breadboard, LEDs facing you. The pins are labelled on the back: 1 DIN, 2 5V, 3 GND, 4 DOUT."

  manual "Wire the ring" \
"Ring pin 1 (DIN) -> GP2 (physical pin 4).
Ring pin 2 (5V) -> red rail (that's VBUS, pin 40).
Ring pin 3 (GND) -> blue rail (that's GND, pin 3).
Ring pin 4 (DOUT): leave it empty. It's for chaining another ring."

  manual "Check before you power up" \
"Trace the three ring wires. 5 V from the red rail goes ONLY to ring pin 2, never to a GP pin. Nothing else is on GP2 or GP5. The slider still has pins 28, 34 and 36, and nothing from it touches the red rail. Happy? Plug the USB cable back in."

  cmd "Is the Pico there?" \
"mpremote lists the USB serial devices it can see." \
"$MPR connect list"

  cmd "Test the ring: all twelve, dim white" \
"A quick check that every LED works. Expect all twelve to glow dim white. One or more dark? See the troubleshooting at the end." \
"$MPR exec \"from machine import Pin; from neopixel import NeoPixel; r=NeoPixel(Pin(2), 12); r.fill((6, 6, 6)); r.write(); print('All 12 on, dim white')\""

  # ── Part 3: code ───────────────────────────────────────────────────
  cmd "Activity 1: one LED" \
"ring[0] = (10, 0, 0) sets the first LED red, and write() shows it. Edit the 0 to any number up to 11 and run it again to light a different one. Every script starts by clearing the ring, because addressable LEDs remember their last colour." \
"$(show_and_run 01_one_led.py)"

  cmd "Activity 2: four LEDs" \
"Set LEDs 0, 3, 6 and 9 blue, one line each, then a single write() shows all four at once. Like the quarter hours on a clock." \
"$(show_and_run 02_four_leds.py)"

  cmd "Activity 2b: the same, from a list" \
"Four lines become a list, myleds = [0, 3, 6, 9], and a for loop that visits each number in turn. To light other LEDs you change the list, not the code." \
"$(show_and_run 03_list_loop.py)"

  cmd "Activity 3: one at a time" \
"Add time.sleep(1) inside the for loop, and each LED lights a second after the one before. Where a line sits, inside or outside the loop, changes what it does." \
"$(show_and_run 04_delay.py)"

  cmd "Activity 4: spinning (Ctrl+C to stop)" \
"Wrap the for loop in while True and it repeats forever. Each LED is cleared before the next lights, so one light chases round the ring." \
"$(show_and_run 05_spin.py)"

  cmd "Activity 5: bouncing (FAST, Ctrl+C to stop)" \
"range(12) counts 0 to 11 so the light goes round, then reversed(range(12)) counts 11 down to 0 so it comes back. The light() function saves writing the same four lines twice." \
"$(show_and_run 06_bounce.py)"

  cmd "Activity 6: the spinning wheel of colour (FAST, Ctrl+C to stop)" \
"random.randint(0, 100) picks a new red, green and blue for each lap. Set FILL = True at the top to leave each LED lit, so the ring fills with colour instead of a single light chasing round." \
"$(show_and_run 07_colour_wheel.py)"

  cmd "Activity 7: the random ring (FAST FLASHING, Ctrl+C to stop)" \
"Now the LED is random too: random.randint(0, 11) picks one of the twelve, and it gets a random colour. Note that randint includes both ends, unlike range()." \
"$(show_and_run 08_random_ring.py)"

  cmd "Extra: a turning rainbow (Ctrl+C to stop)" \
"Day 6's colour wheel, spread round the ring: each LED is 1/12 of the way further round the wheel than the one before. Shifting everything a little each frame makes the rainbow turn. BRIGHTNESS at the top keeps it gentle." \
"$(show_and_run 09_rainbow.py)"

  cmd "Extra: slider sets the speed (FAST at one end, Ctrl+C to stop)" \
"The guide left the slider in for this. Its reading becomes a delay from 20 ms to about half a second. The % 12 wraps the LED number back to 0 after 11, and (led - 1) % 12 turns -1 into 11 for the dim tail. Start with the slider at the slow end." \
"$(show_and_run 10_slider_speed.py)"

  cmd "Extra: slider as a gauge (Ctrl+C to stop)" \
"Day 4's bar graph, but round. The slider is scaled to 0 to 12 LEDs: green, then amber, then red. It averages readings and uses Day 7's LOW and HIGH dead zones, so it reaches 0 and 12 without twitching." \
"$(show_and_run 11_slider_gauge.py)"

  cmd "Turn everything off" \
"Addressable LEDs keep their last colour. This sends (0, 0, 0) to all twelve." \
"$MPR exec \"from machine import Pin; from neopixel import NeoPixel; r=NeoPixel(Pin(2), 12); r.fill((0, 0, 0)); r.write(); print('Ring off')\""

  explain "If the ring doesn't light" \
"1) Nothing at all: check the rails have power, VBUS (pin 40) on red and GND (pin 3) on blue, then ring pin 2 on red and pin 3 on blue.  2) Still nothing: the data wire is on pin 4 (DOUT) instead of pin 1 (DIN). Check the labels on the back.  3) An extra LED lights: a Day 6 LED is still on GP2.  4) ImportError for NeoPixel: neopixel is built into MicroPython, so check the Day 1 firmware is on the Pico.  5) Still nothing after rewiring: the Pi Hut says the ring may be faulty, and to contact their support."

  # ── Part 4: save your work ─────────────────────────────────────────
  cmd "Commit today's work" \
"Save Day 8 in git. Check git status first so you know exactly what's going in." \
"git status --short && git add README.md let-it-glow/README.md let-it-glow/day08 && git commit -m 'Day 8: rainbow ring'"

  explain "Day 8 recap" \
"Twelve LEDs on one data wire, each addressed by an index from 0 to 11. You set several before one write(), drove patterns from a list with for loops, repeated them forever with while True, went backwards with reversed(), and added chance with random. The extras spread a rainbow round the ring and brought back the Day 7 slider. LEAVE THE CIRCUIT AS IT IS: the guide says Day 9's instructions come at the start of tomorrow's box."
}

dn_main "$@"
