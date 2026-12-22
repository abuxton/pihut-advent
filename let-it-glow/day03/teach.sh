#!/usr/bin/env bash
# Day 3 – Incredible Inputs: two buttons tell the Pico what to do
#   ./let-it-glow/day03/teach.sh --help      what's covered, modes, keys
#   ./let-it-glow/day03/teach.sh --dry-run   read the whole lesson, run nothing
#   ./let-it-glow/day03/teach.sh             do it, step by step
cd "$(dirname "$0")/../.." || exit 1
. lib/do-nothing.sh

DN_TITLE="Day 3 – Incredible Inputs"
DN_DESC="Add a red and a green tactile button to yesterday's LED circuit. Learn about inputs versus outputs, the 3.3 V rail, floating pins and pull-down resistors, and why buttons straddle the centre gap. Then read the buttons from code with if statements, control the LED, toggle it, and keep a count in a variable. Two extras: a clean once-per-press toggle (edge detection and debouncing) and a two-player reaction game."
MPR=".venv/bin/python -m mpremote"   # survives the repo folder moving; .venv/bin/mpremote does not
DAY="let-it-glow/day03"

show_and_run() { # file – print the file, then run it on the Pico
  echo "cat $DAY/$1; echo '--- running on the Pico ---'; $MPR run $DAY/$1"
}

dn_steps() {
  guide "https://thepihut.com/blogs/raspberry-pi-tutorials/let-it-glow-maker-advent-calendar-day-3-incredible-inputs"

  # ── Part 1: the theory, with a brew ────────────────────────────────
  explain "What's in box #3" \
"A red and a green 12 mm square tactile button (with caps) and five male-to-male jumper wires. Keep yesterday's LED circuit on GP14 in place: today uses it again."

  explain "Inputs vs outputs" \
"On Day 2 GP14 was an OUTPUT: the Pico set the voltage to light the LED. Today GP2 and GP3 are INPUTS: the Pico reads the voltage that's already there. A reading of 1 means about 3.3 V (HIGH) and 0 means about 0 V (LOW)."

  explain "How a tactile button is wired inside" \
"A tactile button has four legs in two pairs. Each pair is always joined inside. Pressing the button joins the two pairs together. That's why the button straddles the centre gap of the breadboard: the gap keeps the pairs apart, so the button only connects when pressed. Turned the wrong way, it acts as if it's always pressed."

  explain "Floating pins and pull-down resistors" \
"An input pin that's connected to nothing is 'floating'. It picks up stray electrical noise and reads 0 or 1 at random. To fix that, the Pico has a weak resistor inside each pin that can gently pull it to GND (a pull-down) or to 3.3 V (a pull-up). Today we use Pin.PULL_DOWN: the pin reads 0 until the button connects it to the 3.3 V rail, and then it reads 1. The connection to 3.3 V wins easily over the weak pull-down."

  explain "Pins for today" \
"3V3 OUT is physical pin 36. It feeds the red (+) rail. GP2 is physical pin 4 (red button) and GP3 is physical pin 5 (green button). GP14, physical pin 19, is still yesterday's LED. Check them on https://pico.pinout.xyz. Careful: pin 36 is 3V3 OUT, but pin 39 (VSYS) and pin 40 (VBUS) carry up to 5 V. Don't use those."

  # ── Part 2: build the circuit ──────────────────────────────────────
  manual "Unplug the Pico" \
"Disconnect USB before adding anything. Check yesterday's LED and resistor are still wired to GP14 and GND."

  manual "Power the rail" \
"Jumper from 3V3 OUT (physical pin 36) to the top red (+) rail of the breadboard. Every button will take its 3.3 V from this rail."

  manual "Place the buttons" \
"Push both buttons in so they straddle the centre gap, with the green on the LEFT and the red on the RIGHT, some way from the Pico. They're stiff, so press firmly and evenly. Press the caps on."

  manual "Wire the buttons" \
"For each button: a jumper from its top-left leg's lane to the red (+) rail.
Then from the bottom-right leg's lane: the green (left) button to GP3 (physical pin 5), and the red (right) button to GP2 (physical pin 4).
Bottom-right and top-left are diagonally opposite, so they're on different internal pairs. That's the pair the press joins."

  manual "Check before you power up" \
"Trace each path: rail -> button -> GP pin. Nothing from the rail should go straight to a GP pin without a button in between. Nothing should touch GND except the LED's cathode jumper. Happy? Plug the USB cable back in."

  cmd "Is the Pico there?" \
"mpremote lists the USB serial devices it can see." \
"$MPR connect list"

  cmd "Test the inputs before writing a program" \
"Hold down the RED button, then press [r]. This reads both pins once. Expect GP2 = 1 and GP3 = 0. Try again holding green and you should get the opposite. If a pin reads 1 with nothing pressed, that button is in sideways or a wire is on the wrong leg." \
"$MPR exec \"from machine import Pin; r=Pin(2,Pin.IN,Pin.PULL_DOWN); g=Pin(3,Pin.IN,Pin.PULL_DOWN); print('GP2 red =', r.value(), ' GP3 green =', g.value())\""

  # ── Part 3: code ───────────────────────────────────────────────────
  cmd "Activity 1: read the red button (Ctrl+C to stop)" \
"Pin(2, Pin.IN, Pin.PULL_DOWN) makes GP2 an input with the pull-down on. 'if ... == 1:' runs its indented block only when the test is true. Note the double == : it means 'is equal to', while a single = stores a value." \
"$(show_and_run 01_red_button.py)"

  cmd "Activity 2: both buttons (Ctrl+C to stop)" \
"Two separate if statements, each checked every time round the loop. Press both at once and you get both messages." \
"$(show_and_run 02_both_buttons.py)"

  cmd "Activity 3: buttons control the LED (Ctrl+C to stop)" \
"Inputs and outputs together: green sets GP14 HIGH, red sets it LOW. Nothing is pressed? Then neither if runs and the LED stays as it was." \
"$(show_and_run 03_led_on_off.py)"

  cmd "Activity 4: toggle with one button (Ctrl+C to stop)" \
"toggle() flips an output: on becomes off and off becomes on. Tap the red button. Now HOLD it: the LED flickers, because every 0.2 s the loop sees it's still pressed and toggles again. Keep that in mind for the first extra." \
"$(show_and_run 04_toggle.py)"

  cmd "Activity 5: a counter (Ctrl+C to stop)" \
"count is a variable that keeps its value between loops. count = count + 1 means 'work out count plus one, then store that in count'. Green counts up, red counts down, and negative numbers are fine." \
"$(show_and_run 05_counter.py)"

  cmd "Activity 6: blinky counter (Ctrl+C to stop)" \
"The LED goes off at the top of every loop and on whenever a press is counted. So each count shows as a 0.2 s blink: feedback from the LED as well as the screen." \
"$(show_and_run 06_blinky_counter.py)"

  cmd "Extra: a clean toggle, once per press (Ctrl+C to stop)" \
"Fixes Activity 4's flicker. Instead of 'is it pressed?' it asks 'has it JUST been pressed?' by remembering the last reading and looking for a change from 0 to 1. That change is called a rising edge. It checks every 20 ms, which also ignores contact 'bounce': the few milliseconds of 0-1-0-1 flicker as the metal contacts meet. Hold the button as long as you like: one press, one toggle." \
"$(show_and_run 07_clean_toggle.py)"

  cmd "Extra: two-player reaction game (Ctrl+C to stop)" \
"Grab a friend: red player and green player. After a random 2 to 5 seconds the LED lights, and the first to press wins. Press too early and the other player gets the point. New ideas: the random module, time.ticks_ms() for timing in milliseconds, and a function that returns a value." \
"$(show_and_run 08_reaction_game.py)"

  cmd "Turn everything off" \
"Outputs keep their last state after a program stops. This sets the LEDs LOW. Inputs need no tidying." \
"$MPR exec \"from machine import Pin; Pin(14, Pin.OUT).value(0); Pin(25, Pin.OUT).value(0); print('All off')\""

  explain "If a button doesn't work" \
"1) Reads 1 all the time: the button is rotated 90 degrees, so its joined legs cross the gap. Turn it a quarter turn. Or a jumper is on a leg of the wrong pair: use the diagonally opposite leg.  2) Never reads 1: the rail isn't connected to 3V3 OUT (pin 36), or a jumper isn't in the button's lane.  3) Swapped colours: GP2 and GP3 jumpers are the wrong way round.  4) The button pops out: press it in firmly or move it along the breadboard."

  # ── Part 4: save your work ─────────────────────────────────────────
  cmd "Commit today's work" \
"Save Day 3 in git. Check git status first so you know exactly what's going in." \
"git status --short && git add README.md let-it-glow/README.md let-it-glow/day03 && git commit -m 'Day 3: incredible inputs'"

  explain "Day 3 recap" \
"You learned about inputs versus outputs, how tactile buttons are wired inside, the 3.3 V rail, and floating pins fixed with pull-down resistors. In code you used Pin.IN with Pin.PULL_DOWN, if statements and ==, toggle(), and a counter variable. In the extras you met edge detection, debouncing, random and ticks_ms. LEAVE THE CIRCUIT IN PLACE: Day 4 builds on it."
}

dn_main "$@"
