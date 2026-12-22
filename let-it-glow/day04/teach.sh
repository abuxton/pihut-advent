#!/usr/bin/env bash
# Day 4 – Brilliant Bar Graphs: five LEDs in one package, driven from a list
#   ./let-it-glow/day04/teach.sh --help      what's covered, modes, keys
#   ./let-it-glow/day04/teach.sh --dry-run   read the whole lesson, run nothing
#   ./let-it-glow/day04/teach.sh             do it, step by step
cd "$(dirname "$0")/../.." || exit 1
. lib/do-nothing.sh

DN_TITLE="Day 4 – Brilliant Bar Graphs"
DN_DESC="Swap Day 2's single LED for a 5-segment bar graph and a network resistor, keeping the Day 3 buttons. Learn how a bar graph is five LEDs in one package, how a network resistor shares one GND pin between five resistors, and how to read resistor codes. In code: lists, for loops over a list, reversed(), list indexes starting at 0, random.randint, nested if/else and pass. Two extras: a binary counter and a debounced level meter."
MPR=".venv/bin/python -m mpremote"   # survives the repo folder moving; .venv/bin/mpremote does not
DAY="let-it-glow/day04"
SEGS="[Pin(p, Pin.OUT) for p in (13, 12, 11, 10, 9)]"

show_and_run() { # file – print the file, then run it on the Pico
  echo "cat $DAY/$1; echo '--- running on the Pico ---'; $MPR run $DAY/$1"
}

dn_steps() {
  guide "https://thepihut.com/blogs/raspberry-pi-tutorials/let-it-glow-maker-advent-calendar-day-4-brilliant-bar-graphs"

  # ── Part 1: the theory, with a brew ────────────────────────────────
  explain "What's in box #4" \
"A 5-segment bar graph display, a network resistor and six male-to-male jumper wires. Today the Day 2 LED and its resistor come out. The Day 3 buttons stay."

  explain "A bar graph is five LEDs in a box" \
"Each segment is its own LED, with its own anode (+) and cathode (-) leg: ten legs for five LEDs. One corner of the display has a flat edge. That marks the cathode (-) side. The anodes are on the opposite side. Like the Day 2 LED, wired backwards it simply won't light."

  explain "A network resistor is five resistors in a row" \
"Each LED needs its own current-limiting resistor, just like Day 2. Five separate resistors means a lot of fiddly legs, so a network resistor packs five into one strip. One end of every resistor is joined to a single COMMON pin, marked with a dot next to the letter A. That pin goes to GND, and each of the other pins goes to one segment's cathode. The value is printed on the body: a code like 331 means 33 followed by 1 zero, so 330 ohm. Have a look at yours."

  explain "Why one resistor per LED, not one for all?" \
"You might think one resistor on the shared GND wire would do. But then all the lit segments share its current, so each one gets dimmer as more light up. With a resistor for each LED, every segment gets the same current however many are on."

  explain "Pins for today" \
"Segments 1 to 5: GP13 (pin 17), GP12 (pin 16), GP11 (pin 15), GP10 (pin 14) and GP9 (pin 12). Note the jump: pin 13, between GP10 and GP9, is a GND pin, so skip it. The network resistor's dot pin goes to GND at pin 18. The buttons stay on GP2 (pin 4) and GP3 (pin 5), with 3V3 OUT (pin 36) on the rail. Check them all on https://pico.pinout.xyz."

  # ── Part 2: build the circuit ──────────────────────────────────────
  manual "Unplug the Pico" \
"Disconnect USB. More wires today means more chances to get one wrong."

  manual "Remove the Day 2 LED" \
"Take out the red LED, its 100 ohm resistor and their two jumpers, and put them back in box #2. Leave both buttons and their wires exactly where they are."

  manual "Place the bar graph" \
"Push the bar graph in so it straddles the centre gap, with the flat corner (the cathode side) on the LOWER side of the breadboard. Press evenly: ten legs need to line up."

  manual "Place the network resistor" \
"Put the network resistor in the lower half, so that each of its pins except the dot pin shares a lane with one of the bar graph's lower (cathode) legs. The dot pin hangs off the end, in a lane of its own, NOT connected to the bar graph."

  manual "Wire it to the Pico" \
"GND: from the resistor's dot-pin lane to GND (physical pin 18).
Segments: from each upper (anode) leg's lane to the Pico, in order: GP13 (pin 17), GP12 (pin 16), GP11 (pin 15), GP10 (pin 14), and skip pin 13 (GND) for GP9 (pin 12).
That's six jumpers: the ones in the box."

  manual "Check before you power up" \
"Trace each segment: GP pin -> anode leg -> LED -> cathode leg -> network resistor pin -> dot pin -> GND. Is the flat corner at the bottom? Is the dot pin on its own lane? Are the buttons still on GP2 and GP3? Happy? Plug the USB cable back in."

  cmd "Is the Pico there?" \
"mpremote lists the USB serial devices it can see." \
"$MPR connect list"

  cmd "Wiggle test: all five on" \
"Lights every segment for 5 seconds, then turns them off. While they're lit, gently wiggle each jumper. A segment that flickers or stays dark has a loose leg or a wire in the wrong lane." \
"$MPR exec \"from machine import Pin; import time; s=$SEGS; [x.value(1) for x in s]; time.sleep(5); [x.value(0) for x in s]; print('Wiggle test done')\""

  # ── Part 3: code ───────────────────────────────────────────────────
  cmd "Activity 1: test each segment" \
"Five Pin objects, lit one per second, then all off. It works, but look how repetitive it is: five near-identical lines, twice. Activity 2 fixes that." \
"$(show_and_run 01_segment_test.py)"

  cmd "Activity 2: lists" \
"A list keeps several things in order inside square brackets. 'for led in segments:' runs the loop once for each item, with led standing for that item. The name led is your choice: just use the same name inside the loop." \
"$(show_and_run 02_lists.py)"

  cmd "Activity 3: scanner (Ctrl+C to stop)" \
"reversed(segments) walks the same list backwards, so the light sweeps left, then right. Change DELAY to speed it up or slow it down." \
"$(show_and_run 03_scanner.py)"

  cmd "Activity 4: random twinkle (Ctrl+C to stop)" \
"segments[r] picks one item by its position, called its index. Indexes start at 0, so five items are segments[0] to segments[4]. That's why it's random.randint(0, 4) and not (1, 5): asking for segments[5] gives an IndexError." \
"$(show_and_run 04_random.py)"

  cmd "Activity 5: buttons fill and empty the bar (Ctrl+C to stop)" \
"Red lights the next segment, green turns the last one off. count holds the index of the last lit segment, starting at -1 (none lit). The if inside an if (a nested if) stops count going past 4 or below -1. pass means 'do nothing', because Python needs at least one line in every block." \
"$(show_and_run 05_button_bar.py)"

  cmd "Extra: count in binary (Ctrl+C to stop)" \
"Five LEDs, on or off, are five bits: enough for 0 to 31. GP9 is worth 1, GP10 2, GP11 4, GP12 8, and GP13 16. Add up the lit segments to get the number. The terminal prints each number in binary too, so you can check." \
"$(show_and_run 06_binary_counter.py)"

  cmd "Extra: a debounced level meter (Ctrl+C to stop)" \
"Activity 5 again, tidied up with Day 3's edge detection: one press, one step, however long you hold it. A function, show_level(), can draw any level from 0 to 5, and min() and max() keep it in range, so there's no need for pass. Press both buttons at once to clear it." \
"$(show_and_run 07_level_meter.py)"

  cmd "Turn everything off" \
"Outputs keep their last state when a program stops. This sets all five segments LOW." \
"$MPR exec \"from machine import Pin; s=$SEGS; [x.value(0) for x in s]; print('All off')\""

  explain "If a segment doesn't light" \
"1) None light: the bar graph is upside down (flat corner should be at the bottom), or the dot pin isn't on GND.  2) One doesn't light: its jumper is in the wrong lane, its leg isn't pushed in, or it lost its network resistor pin.  3) Segments light in the wrong order: two GP jumpers are swapped.  4) A segment is always faint or flickers: run the wiggle test and reseat that leg."

  # ── Part 4: save your work ─────────────────────────────────────────
  cmd "Commit today's work" \
"Save Day 4 in git. Check git status first so you know exactly what's going in." \
"git status --short && git add README.md let-it-glow/README.md let-it-glow/day04 && git commit -m 'Day 4: brilliant bar graphs'"

  explain "Day 4 recap" \
"You learned that a bar graph is five LEDs in one package, that a network resistor shares one GND pin between five resistors, how to read a resistor code, and why each LED gets its own resistor. In code you used lists, for loops over a list, reversed(), indexes that start at 0, random.randint, nested if/else and pass. The extras added binary, functions, enumerate, min and max. LEAVE THE CIRCUIT IN PLACE: Day 5 builds on it."
}

dn_main "$@"
