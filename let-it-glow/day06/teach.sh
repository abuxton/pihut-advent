#!/usr/bin/env bash
# Day 6 – See the RGB: two addressable RGB LEDs, any colour you like
#   ./let-it-glow/day06/teach.sh --help      what's covered, modes, keys
#   ./let-it-glow/day06/teach.sh --dry-run   read the whole lesson, run nothing
#   ./let-it-glow/day06/teach.sh             do it, step by step
cd "$(dirname "$0")/../.." || exit 1
. lib/do-nothing.sh

DN_TITLE="Day 6 – See the RGB"
DN_DESC="Clear the breadboard and wire two 10 mm addressable RGB LEDs, powered from 5 V (VBUS) for the first time. Learn how an addressable LED hides three LEDs and a controller chip in one package, how to tell its four legs apart, and why these LEDs take green and red the other way round. In code: the neopixel module, colour tuples, fill() and write(), colours as variables, cycling through a list, fading with range() and reversed(), and two LEDs on two pins. Two extras: a rainbow in true RGB (fixing the colour order) and a pair of flickering candles. WARNING: some activities flash quickly."
MPR=".venv/bin/python -m mpremote"   # survives the repo folder moving; .venv/bin/mpremote does not
DAY="let-it-glow/day06"
LEDS="from machine import Pin; from neopixel import NeoPixel; L=[NeoPixel(Pin(p), 1) for p in (2, 5)]"

show_and_run() { # file – print the file, then run it on the Pico
  echo "cat $DAY/$1; echo '--- running on the Pico ---'; $MPR run $DAY/$1"
}

dn_steps() {
  guide "https://thepihut.com/blogs/raspberry-pi-tutorials/let-it-glow-maker-advent-calendar-day-6-see-the-rgb"

  # ── Part 1: the theory, with a brew ────────────────────────────────
  explain "A warning first" \
"Some of today's activities have fast flashing lights, which may not be suitable for people with photosensitive epilepsy. The cycling activity says so before it runs, and you can slow it down by changing one number."

  explain "What's in box #6" \
"Two 10 mm RGB addressable LEDs and six male-to-male jumper wires. Today you clear the breadboard completely: the bar graph, network resistor, DIP switch and all their wires come out."

  explain "Three LEDs and a tiny computer" \
"Each of these LEDs hides three LEDs inside, red, green and blue, plus a tiny controller chip. Mix the three at different brightnesses and you get almost any colour. The chip is what makes it ADDRESSABLE: instead of one GPIO pin per colour, you send it a stream of numbers down a single data wire and it sets its own colours. The Pi Hut say they're from the WS281x family, which MicroPython drives with its built-in neopixel module."

  explain "Four legs, four jobs" \
"Hold the LED with the legs pointing down. Left to right: leg 1 is 5 V, leg 2 is DATA OUT (the longest leg), leg 3 is GND and leg 4 is DATA IN. The legs are different lengths on purpose, so use the longest one, leg 2, to find your place. DATA OUT is for chaining one LED to the next. Today each LED gets its own data pin instead, so leg 2 stays unconnected."

  explain "5 V for the first time" \
"Until now everything ran from 3.3 V. These LEDs want 5 V, so today you use VBUS, physical pin 40, which carries the 5 V coming in from the USB cable. That's the pin Day 3 told you to keep away from, because 5 V on a GPIO input can damage the Pico. So: VBUS goes ONLY to the LEDs' leg 1, never to a GP pin. The data wire still comes from a 3.3 V GPIO pin, and these LEDs are happy with that."

  explain "Colours in the wrong order" \
"A colour is three numbers from 0 to 255, like (0, 0, 255). With these LEDs the first number is GREEN and the second is RED, so red is (0, 255, 0) and green is (255, 0, 0). Blue stays third. The guide calls them GRB for that reason. If you're curious why, the first extra explains it and shows how to make (255, 0, 0) mean red."

  explain "Pins for today" \
"VBUS 5 V is physical pin 40, to the red rail. GND is physical pin 3, to the blue rail. LED 1's data goes to GP2 (pin 4). LED 2's data goes to GP5 (pin 7). Both LEDs take 5 V and GND from the same two rails. Check them all on https://pico.pinout.xyz."

  # ── Part 2: build the circuit ──────────────────────────────────────
  manual "Unplug the Pico" \
"Disconnect USB before changing anything."

  manual "Clear the board" \
"Take out the bar graph, network resistor, DIP switch and every jumper wire, including the old 3.3 V rail jumper. Put the parts back in their boxes. Only the Pico stays."

  manual "Power the rails" \
"Jumper from VBUS (physical pin 40) to the red (+) rail. Jumper from GND (physical pin 3) to the blue (-) rail. Double-check the first one: pin 40 is the corner pin next to the USB socket."

  manual "Fit LED 1" \
"Push LED 1 into the breadboard with legs 1 to 4 going left to right, each leg in its own lane. Find the longest leg (leg 2) first and work out from there. Then:
leg 1 (5 V) -> red rail, leg 3 (GND) -> blue rail, leg 4 (DATA IN) -> GP2 (pin 4). Leave leg 2 unconnected."

  manual "Check before you power up" \
"Trace it: VBUS only goes to the red rail and leg 1. Nothing from the red rail touches a GP pin. GND goes to the blue rail and leg 3. Leg 4 goes to GP2. Happy? Plug the USB cable back in."

  cmd "Is the Pico there?" \
"mpremote lists the USB serial devices it can see." \
"$MPR connect list"

  cmd "Test LED 1: a dim blue" \
"Sets LED 1 to a gentle blue, (0, 0, 30), without running a program. Nothing at all? Check leg 4 is on GP2 and the rails are powered. Wrong colour? Fine for now: that's the colour order, coming up." \
"$MPR exec \"$LEDS; L[0].fill((0, 0, 30)); L[0].write(); print('LED 1 should be dim blue')\""

  # ── Part 3: code ───────────────────────────────────────────────────
  cmd "Activity 1: one colour" \
"NeoPixel(Pin(2), 1) means 'LEDs on GP2, and there's 1 of them'. fill() sets the colour and write() sends it, so nothing changes until you write(). Afterwards, edit the file: try 10 instead of 255 to dim it, or (150, 0, 0) for a medium green." \
"$(show_and_run 01_one_colour.py)"

  cmd "Activity 2: colours as variables" \
"Remembering three numbers for every colour gets old fast. A variable like red = (0, 255, 0) gives the tuple a name. The mixed colours, like white and orange, are the guide's tested values: mixing light doesn't always work the way the numbers suggest." \
"$(show_and_run 02_colour_variables.py)"

  cmd "Activity 3: cycle through the colours (FAST FLASHING, Ctrl+C to stop)" \
"Day 4's lists again: put the colours in a list and a for loop shows each one for 0.1 s. Change the sleep to 0.5 for something calmer. Ctrl+C turns the LED off on the way out." \
"$(show_and_run 03_cycle.py)"

  cmd "Activity 4: fade (Ctrl+C to stop)" \
"range(255) counts up from 0, so the first number (green) gets brighter. reversed(range(255)) counts down, fading the second number (red) away. Small steps with a 5 ms pause look smooth to your eye." \
"$(show_and_run 04_fade.py)"

  manual "Fit LED 2" \
"Unplug USB. Fit LED 2 the same way as LED 1, legs 1 to 4 left to right: leg 1 -> red rail, leg 3 -> blue rail, leg 4 (DATA IN) -> GP5 (pin 7). Leg 2 unconnected. Both LEDs share the 5 V and GND rails, so one VBUS pin is enough. Plug back in."

  cmd "Test both LEDs: dim blue and dim green" \
"LED 1 on GP2 should be dim blue and LED 2 on GP5 dim green (with these LEDs, green is the FIRST number)." \
"$MPR exec \"$LEDS; L[0].fill((0, 0, 30)); L[0].write(); L[1].fill((30, 0, 0)); L[1].write(); print('LED 1 blue, LED 2 green')\""

  cmd "Activity 5: pass the light (Ctrl+C to stop)" \
"Two NeoPixel objects, one per pin. LED 1 fades up, snaps off, and LED 2 fades out from full, so the light seems to jump across." \
"$(show_and_run 05_two_leds.py)"

  cmd "Extra: a rainbow in true RGB (Ctrl+C to stop)" \
"Why is red (0, 255, 0)? MicroPython's neopixel module expects the more common type of LED, which wants green first, so it quietly swaps your first two numbers. These LEDs want red first, so the swap goes the wrong way. Setting ORDER = (0, 1, 2, 3) says 'send them as given', and red is (255, 0, 0) again. It shows red for 2 seconds to prove it, then runs a smooth rainbow, at 30% brightness because 10 mm LEDs are very bright." \
"$(show_and_run 06_rainbow.py)"

  cmd "Extra: two flickering candles (Ctrl+C to stop)" \
"A warm orange whose brightness wobbles at random, at uneven intervals, separately on each LED. random.randint does all the work. Put a paper cup over them and dim the lights." \
"$(show_and_run 07_candles.py)"

  cmd "Turn everything off" \
"Addressable LEDs keep showing their last colour until told otherwise. This sends (0, 0, 0) to both." \
"$MPR exec \"$LEDS; [(x.fill((0, 0, 0)), x.write()) for x in L]; print('All off')\""

  explain "If an LED doesn't light" \
"1) Nothing at all: check the rails. Is VBUS (pin 40) on the red rail, GND (pin 3) on the blue, and is leg 1 on red and leg 3 on blue?  2) Still nothing: the data wire is on leg 2 (DATA OUT) instead of leg 4 (DATA IN). Find the longest leg again.  3) Wrong colours: that's the GRB order, not a fault.  4) LED 2 does what LED 1 should: the two data wires are swapped.  5) One LED dark, the other fine: that LED is probably in back to front (legs 4-3-2-1). The longest leg (2) must be second from the left. The next step checks it."

  cmd "Check the LED data pins" \
"If an LED stays dark, this checks its data pin. The Pico pulls each pin up, then down. A healthy pin reads 1 then 0. A pin that reads 0 both times is tied to ground: usually that LED is in back to front, or its data wire shares a row with GND (pin 3 sits right next to GP2). Unplug USB, fix the wiring, then run this again." \
"$MPR exec \"from machine import Pin; [print('GP%d' % n, 'pull-up ->', Pin(n, Pin.IN, Pin.PULL_UP).value(), ' pull-down ->', Pin(n, Pin.IN, Pin.PULL_DOWN).value()) for n in (2, 5)]\""

  # ── Part 4: save your work ─────────────────────────────────────────
  cmd "Commit today's work" \
"Save Day 6 in git. Check git status first so you know exactly what's going in." \
"git status --short && git add README.md let-it-glow/README.md let-it-glow/day06 && git commit -m 'Day 6: see the RGB'"

  explain "Day 6 recap" \
"You met addressable RGB LEDs: three LEDs and a controller chip in one package, set over a single data wire. You used 5 V from VBUS for the first time, and learned why it must never reach a GP pin. In code you used the neopixel module, colour tuples, fill() and write(), colours in variables and lists, and fading with range() and reversed(). The extras fixed the colour order with ORDER and made a rainbow and candles. The guide doesn't say what to keep for Day 7, so leave the LEDs in until it does."
}

dn_main "$@"
