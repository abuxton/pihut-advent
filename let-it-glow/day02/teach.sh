#!/usr/bin/env bash
# Day 2 – Lighting LEDs: your first circuit on the breadboard
#   ./let-it-glow/day02/teach.sh --help      what's covered, modes, keys
#   ./let-it-glow/day02/teach.sh --dry-run   read the whole lesson, run nothing
#   ./let-it-glow/day02/teach.sh             do it, step by step
cd "$(dirname "$0")/../.." || exit 1
. lib/do-nothing.sh

DN_TITLE="Day 2 – Lighting LEDs"
DN_DESC="Build your first circuit: a red LED and a 100 ohm resistor on GP14. Learn about LED polarity, current-limiting resistors, breadboard lanes, and physical pins versus GP numbers. Then control the LED from code with time.sleep, while loops, for loops and range(), plus two extras: Morse code and a PWM fade."
MPR=".venv/bin/python -m mpremote"   # survives the repo folder moving; .venv/bin/mpremote does not
DAY="let-it-glow/day02"

show_and_run() { # file – print the file, then run it on the Pico
  echo "cat $DAY/$1; echo '--- running on the Pico ---'; $MPR run $DAY/$1"
}

dn_steps() {
  guide "https://thepihut.com/blogs/raspberry-pi-tutorials/let-it-glow-maker-advent-calendar-day-2-lighting-leds"

  # ── Part 1: the theory, with a brew ────────────────────────────────
  explain "What's in box #2" \
"A 15 mm diffused 'blocky' red LED, a 100 ohm resistor and two male-to-male jumper wires. Keep yesterday's Pico seated in the breadboard."

  explain "LEDs have a right way round" \
"LED stands for Light Emitting Diode. A diode only lets current flow one way, so an LED has polarity. The + leg is the anode and the - leg is the cathode. On most LEDs the anode is the longer leg. This blocky LED's legs are the same length, so look for the text on its side: the leg on that side is the anode (+). Wired backwards it just won't light. You haven't broken anything, so turn it round."

  explain "Why the resistor?" \
"An LED on its own will draw as much current as it can get, which is bad for the LED and bad for the Pico's GPIO pin. A resistor in series limits that current. Think of a narrow bit of pipe that slows the flow for the whole circuit. It can go on either side of the LED.
Ohm's law, current = voltage / resistance, lets you estimate it. The Pico's pin gives 3.3 V and a red LED uses about 2 V of that, leaving about 1.3 V across the resistor. 1.3 V / 100 ohm = 0.013 A, or roughly 13 mA. A bigger resistor (220 or 330 ohm) means less current and a dimmer LED."

  explain "How a breadboard is wired inside" \
"The long red (+) and blue (-) rails run along the edges. In the middle, each numbered column has 5 holes on each side of the centre gap, and those 5 are connected to each other. They are NOT connected across the gap. Two legs in the same 5-hole lane are joined. Two legs in different lanes are not."

  explain "Physical pins vs GP numbers" \
"The Pico has 40 physical pins, numbered 1 to 40 around the board. The GPIO numbers (GP0 to GP28) are different labels. In code you use the GP number: Pin(14) means GP14, which is physical pin 19. Today you'll also use a GND (ground) pin, physical pin 18, right next to it. Check both on https://pico.pinout.xyz before you wire anything."

  # ── Part 2: build the circuit ──────────────────────────────────────
  manual "Unplug the Pico" \
"Always disconnect USB before building or changing a circuit. A stray wire on a live board is how magic smoke gets out."

  manual "Place the LED" \
"Put the LED in the top-left area of the breadboard, away from the Pico. Its legs are wide apart, so it will span with one empty lane between them. Put the anode (+, the text side) on the LEFT."

  manual "Place the resistor" \
"Put one leg of the resistor in the same lane as the LED's LEFT (anode) leg. Put the other leg in a lane on the other side of the centre gap. Resistors have no polarity, so either way round is fine."

  manual "Wire it to the Pico" \
"Jumper 1: from the resistor's free lane to GP14 (physical pin 19).
Jumper 2: from the LED's RIGHT (cathode) leg lane to GND (physical pin 18).
The circuit is now: GP14 -> resistor -> LED anode -> LED cathode -> GND."

  manual "Check before you power up" \
"Trace the path with your finger: GP14, resistor, LED + leg, LED - leg, GND. Is the anode (text side) on the resistor side? Are any legs sharing a lane they shouldn't? Happy? Plug the USB cable back in."

  cmd "Is the Pico there?" \
"mpremote lists the USB serial devices it can see. You should see one with a Raspberry Pi / MicroPython description." \
"$MPR connect list"

  cmd "Peek at GP14 before we use it" \
"Printing a Pin shows its current mode. This only looks; it changes nothing." \
"$MPR exec \"from machine import Pin; print(Pin(14))\""

  # ── Part 3: code ───────────────────────────────────────────────────
  cmd "Activity 1: light the LED" \
"Pin(14, Pin.OUT) makes GP14 an output. value(1) sets it HIGH (3.3 V), current flows through your circuit and the LED lights. If it doesn't, see the troubleshooting step later on." \
"$(show_and_run 01_light_led.py)"

  cmd "Activity 2: both LEDs" \
"Two Pin objects, two pins: the onboard green LED on GP25 and your red one on GP14. Variable names like green and red are just labels you choose." \
"$(show_and_run 02_both_leds.py)"

  cmd "Activity 3: flash, the long way" \
"import time gives you time.sleep(seconds). This turns the LED on and off twice by writing out every step. It works, but it gets boring fast, which is why loops exist." \
"$(show_and_run 03_flash_basic.py)"

  cmd "Activity 4: flash forever with while (Ctrl+C to stop)" \
"while True: repeats its indented block forever. Indentation matters in Python: the indented lines are inside the loop. Lines starting with # are comments for humans and Python ignores them." \
"$(show_and_run 04_flash_loop.py)"

  cmd "Activity 5: flash ten times with for and range()" \
"range(10) counts 0 to 9, so the loop runs ten times. The print isn't indented, so it runs once, after the loop finishes." \
"$(show_and_run 05_flash_count.py)"

  cmd "Extra: Morse code (Ctrl+C to stop)" \
"A dictionary maps letters to dots and dashes, and a function, flash(), saves repeating yourself. Edit MESSAGE in let-it-glow/day02/06_sos.py to flash your own name." \
"$(show_and_run 06_sos.py)"

  cmd "Extra: fade your LED with PWM (Ctrl+C to stop)" \
"Day 1's breathe trick, now on your own circuit. The try/except catches Ctrl+C so the script can turn the LED off neatly instead of leaving it half lit." \
"$(show_and_run 07_fade.py)"

  cmd "Turn everything off" \
"Pins keep their last state after a program stops. This sets both LEDs LOW." \
"$MPR exec \"from machine import Pin; Pin(14, Pin.OUT).value(0); Pin(25, Pin.OUT).value(0); print('All off')\""

  explain "If the LED didn't light" \
"1) It's backwards: unplug, turn the LED round, and try again.  2) A leg is in the wrong lane: the resistor must share a lane with the anode, and each jumper must share a lane with the part it connects to.  3) Wrong Pico pin: count again on the pinout. Pin 19 is GP14 and pin 18 is GND.  4) The leg isn't pushed fully into the breadboard."

  # ── Part 4: save your work ─────────────────────────────────────────
  cmd "Commit today's work" \
"Save Day 2 in git. Check git status first so you know exactly what's going in." \
"git status --short && git add README.md let-it-glow/README.md let-it-glow/day01 let-it-glow/day02 lib/do-nothing.sh && git commit -m 'Day 2: lighting LEDs, per-day READMEs'"

  explain "Day 2 recap" \
"You learned about LEDs and polarity (anode and cathode), current-limiting resistors and Ohm's law, breadboard lanes, and physical pins versus GP numbers. In code you used the time module, while loops, for loops with range(), comments and indentation, plus a dictionary, a function and PWM in the extras. LEAVE THE CIRCUIT IN PLACE: Day 3 builds on it."
}

dn_main "$@"
