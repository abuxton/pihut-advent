#!/usr/bin/env bash
# Day 5 – Switch the DIP: five switches that stay where you put them
#   ./let-it-glow/day05/teach.sh --help      what's covered, modes, keys
#   ./let-it-glow/day05/teach.sh --dry-run   read the whole lesson, run nothing
#   ./let-it-glow/day05/teach.sh             do it, step by step
cd "$(dirname "$0")/../.." || exit 1
. lib/do-nothing.sh

DN_TITLE="Day 5 – Switch the DIP"
DN_DESC="Swap the Day 3 buttons for a 5-way DIP switch, keeping the Day 4 bar graph. Learn how latching switches differ from momentary buttons and how the DIP switch's legs pair up across the centre gap. In code: if/else, driving outputs from inputs, defining and calling functions, elif, and combining tests with and and or. Two extras: a short version of the switch-to-LED code with lists and zip(), and reading the switches as one binary number."
MPR=".venv/bin/python -m mpremote"   # survives the repo folder moving; .venv/bin/mpremote does not
DAY="let-it-glow/day05"
DIPS="[Pin(p, Pin.IN, Pin.PULL_DOWN) for p in (6, 5, 4, 3, 2)]"
SEGS="[Pin(p, Pin.OUT) for p in (13, 12, 11, 10, 9)]"

show_and_run() { # file – print the file, then run it on the Pico
  echo "cat $DAY/$1; echo '--- running on the Pico ---'; $MPR run $DAY/$1"
}

dn_steps() {
  guide "https://thepihut.com/blogs/raspberry-pi-tutorials/let-it-glow-maker-advent-calendar-day-5-switch-the-dip"

  # ── Part 1: the theory, with a brew ────────────────────────────────
  explain "What's in box #5" \
"A 5-way DIP switch and five male-to-male jumper wires. Today the Day 3 buttons come out and the Day 4 bar graph stays. You'll need five more jumpers than the box gives you, so keep the ones you take off the buttons."

  explain "Momentary vs latching" \
"The Day 3 buttons were MOMENTARY: they only connect while you hold them down. A DIP switch is LATCHING: flick a lever and it stays where you put it until you flick it back. DIP stands for Dual In-line Package, the two rows of legs it shares with many chips. You'll find these setting options inside routers, alarm panels and old PC cards."

  explain "How the DIP switch is wired inside" \
"Five tiny switches in one block, ten legs, five on each side. Each lever has one leg on each side, and ON joins those two legs together. So, like the buttons, the switch straddles the centre gap: each lever then bridges its own pair of lanes, and only when it's ON. The guide doesn't say which way is ON; look for the word ON printed on the switch body."

  explain "Same trick as Day 3: pull-downs" \
"Each switch's top leg goes to the 3.3 V rail and its bottom leg to a GPIO pin. With Pin.PULL_DOWN, the pin reads 0 while the switch is OFF and 1 when it's ON and connecting 3.3 V. Nothing goes to GND: the Pico's internal pull-down takes care of that."

  explain "Pins for today" \
"Switches 1 to 5: GP6 (pin 9), GP5 (pin 7), GP4 (pin 6), GP3 (pin 5) and GP2 (pin 4). Note the jump: pin 8, between GP6 and GP5, is a GND pin, so skip it. The bar graph stays on GP13, GP12, GP11, GP10 and GP9. The 3V3 OUT jumper (pin 36) to the red rail stays too. Check them all on https://pico.pinout.xyz."

  # ── Part 2: build the circuit ──────────────────────────────────────
  manual "Unplug the Pico" \
"Disconnect USB before changing anything."

  manual "Remove the buttons" \
"Take out both Day 3 buttons and their jumpers, and put the buttons back in box #3. KEEP the jumper from 3V3 OUT (pin 36) to the red rail, and keep the spare jumpers handy. Leave the bar graph, network resistor and their wires alone."

  manual "Place the DIP switch" \
"Fit the DIP switch in the rightmost holes, straddling the centre gap. Line the legs up and press gently and evenly: don't force it, the legs bend easily."

  manual "Wire the bottom legs to the Pico" \
"Using the five jumpers from today's box, from each bottom leg's lane:
switch 1 -> GP6 (pin 9), switch 2 -> GP5 (pin 7), switch 3 -> GP4 (pin 6), switch 4 -> GP3 (pin 5), switch 5 -> GP2 (pin 4). Skip pin 8: it's GND."

  manual "Wire the top legs to 3.3 V" \
"Using spare jumpers from earlier boxes(day 2), connect each top leg's lane to the red (+) 3.3 V rail. Five jumpers, one per switch."

  manual "Check before you power up" \
"Trace each switch: 3.3 V rail -> top leg -> lever -> bottom leg -> GP pin. Is the bar graph still wired to GP13 to GP9 and its dot pin to GND? Set all five levers OFF. Happy? Plug the USB cable back in."

  cmd "Is the Pico there?" \
"mpremote lists the USB serial devices it can see." \
"$MPR connect list"

  cmd "Test the switches before writing a program" \
"Set switches 1 and 3 ON and the others OFF, then press [r]. This reads all five once. Expect 1, 0, 1, 0, 0. If a switch reads 1 while it's OFF, it's in sideways or a wire's on the wrong leg. If it reads 0 while it's ON, check its jumper to the rail." \
"$MPR exec \"from machine import Pin; d=$DIPS; print('Switches 1-5:', [x.value() for x in d])\""

  # ── Part 3: code ───────────────────────────────────────────────────
  cmd "Activity 1: which switches are ON? (Ctrl+C to stop)" \
"Five inputs, five if statements, and a 5-second pause between checks. Flick some switches during the pause and watch the next report change." \
"$(show_and_run 01_dip_on.py)"

  cmd "Activity 2: ON or OFF (Ctrl+C to stop)" \
"else gives each if a second branch: it runs when the test is false. Now every switch reports, ON or OFF." \
"$(show_and_run 02_on_off.py)"

  cmd "Activity 3: switches drive the bar graph (Ctrl+C to stop)" \
"Each switch controls one segment. The prints are gone and the pause drops to half a second, so the LEDs follow the switches almost straight away. It's long-winded, and the guide says so on purpose: the first extra shows a shorter way." \
"$(show_and_run 03_dip_leds.py)"

  cmd "Activity 4: functions pick a pattern (Ctrl+C to stop)" \
"def program1(): defines a function: a named, indented block that runs only when you call it with program1(). Switch 1 ON sweeps one way, switch 2 ON sweeps back. elif means 'else if': it's only checked when the if above it was false, so with both ON, switch 1 wins." \
"$(show_and_run 04_functions.py)"

  cmd "Activity 5a: two switches with and (Ctrl+C to stop)" \
"and needs both tests to be true. Switches 1 AND 2 ON sweep one way, and switches 3 AND 4 ON sweep back. One on its own does nothing." \
"$(show_and_run 05_and.py)"

  cmd "Activity 5b: either switch with or (Ctrl+C to stop)" \
"or needs just one test to be true. Now switch 1 OR 2 is enough for the first sweep, and 3 OR 4 for the second." \
"$(show_and_run 06_or.py)"

  cmd "Extra: Activity 3, the short way (Ctrl+C to stop)" \
"The same job as Activity 3 in a few lines. A list comprehension builds all five pins in one line. zip() pairs each switch with its segment, and the switch's 0 or 1 goes straight into the LED's value(). No ifs needed." \
"$(show_and_run 07_mirror_short.py)"

  cmd "Extra: the switches as a binary number (Ctrl+C to stop)" \
"Day 4's binary counter turned round: you set the bits and the Pico does the sum. Switch 1 is worth 16, then 8, 4, 2 and 1. It prints the number whenever it changes. Somewhere in 0 to 31 is a secret number (it's SECRET in the file): find it and the bar graph celebrates." \
"$(show_and_run 08_binary_number.py)"

  cmd "Turn everything off" \
"Outputs keep their last state when a program stops. This sets all five segments LOW. Switches hold their own position, so set the levers how you like." \
"$MPR exec \"from machine import Pin; s=$SEGS; [x.value(0) for x in s]; print('All off')\""

  explain "If a switch doesn't work" \
"1) Reads 1 when OFF: the switch is turned 90 degrees, or a jumper's on the wrong leg.  2) Reads 0 when ON: its top leg isn't connected to the 3.3 V rail, or the rail lost its 3V3 OUT jumper.  3) Wrong switch responds: two GP jumpers are swapped.  4) A lever won't move: support the switch body and use a cocktail stick, not a screwdriver."

  # ── Part 4: save your work ─────────────────────────────────────────
  cmd "Commit today's work" \
"Save Day 5 in git. Check git status first so you know exactly what's going in." \
"git status --short && git add README.md let-it-glow/README.md let-it-glow/day05 && git commit -m 'Day 5: switch the DIP'"

  explain "Day 5 recap" \
"You learned how latching switches differ from momentary buttons and how a DIP switch straddles the gap. In code you used else, drove outputs from inputs, defined and called functions, and combined tests with elif, and, and or. The extras added list comprehensions, zip() and reading switches as binary. LEAVE THE CIRCUIT IN PLACE: the guide will say what to keep tomorrow."
}

dn_main "$@"
