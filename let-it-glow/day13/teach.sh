#!/usr/bin/env bash
# Day 13 – Say It from a Flipper Zero: a bonus, Day 12.5 with no computer
#   ./let-it-glow/day13/teach.sh --help      what's covered, modes, keys
#   ./let-it-glow/day13/teach.sh --dry-run   read the whole lesson, run nothing
#   ./let-it-glow/day13/teach.sh             do it, step by step
cd "$(dirname "$0")/../.." || exit 1
. lib/do-nothing.sh

DN_TITLE="Day 13 – Say It from a Flipper Zero (bonus)"
DN_DESC="A bonus on the Day 12 circuit, with a Flipper Zero and the Day 11 box's jumper wires instead of a computer. Build a message on the Flipper; say.js sends it down a wire, and scroller.py on the Pico shows it on the LCD, saves it and answers. lights.js picks what the strand does, from the Flipper's pad. The Flipper powers it all too."
MPR=".venv/bin/python -m mpremote"   # survives the repo folder moving; .venv/bin/mpremote does not
DAY="let-it-glow/day13"

dn_steps() {
  # ── Part 1: the idea ───────────────────────────────────────────────
  explain "What this is" \
"Day 12.5 needed a computer to run say.sh. Today the Flipper does that job. say.js is a menu for building a message; scroller.py is Day 12.5's, except that it listens for new messages while it scrolls."

  explain "Serial: one wire each way" \
"The two talk over a serial port, or UART. TX on one side goes to RX on the other, so each has a wire to talk on and a wire to listen on, and GND joins them so they agree what 0 volts is. Nothing says how fast the bits come, so both ends are set to the same speed: 115200 a second. The Flipper sends 'SAY your message' and the Pico answers 'SAID'."

  explain "Listening without stopping" \
"scroller.py can't sit and wait for a message, or the scroll would freeze. The UART collects letters in the background, and each time round the loop the script takes whatever has arrived. Only when it finds the end of a line does it have a message."

  # ── Part 2: put the code on ────────────────────────────────────────
  cmd "Are the LCD libraries still on the Pico?" \
"scroller.py needs lcd_api.py and pico_i2c_lcd.py from Day 12, so plug the Pico into your computer. Missing? Run Day 12's steps 14 and 15 (./let-it-glow/day12/teach.sh --from 14)." \
"$MPR ls | grep -E 'lcd_api|pico_i2c_lcd' || echo 'Not there: run ./let-it-glow/day12/teach.sh --from 14'"

  cmd "Install the scroller as main.py" \
"With no computer to start it, the scroller has to start itself, so it goes on as main.py. Your last message, or 'No message yet', should appear." \
"$MPR cp $DAY/scroller.py :main.py + reset"

  manual "Put the apps on the Flipper" \
"In qFlipper's File manager, drag $DAY/say.js and $DAY/lights.js into SD Card/apps/Scripts/."

  # ── Part 3: wire it up ─────────────────────────────────────────────
  manual "Unplug the Pico" \
"Disconnect its USB, and leave it unplugged from here on: the Flipper's 5V and the Pico's USB must never be connected together."

  manual "Wire the Flipper" \
"Use the male-to-male jumpers from the Day 11 box, the keypad's.
Flipper 13 (TX) -> GP1 (pin 2).
Flipper 14 (RX) -> GP0 (pin 1).
Flipper 11 (GND) -> GND (pin 38), with the LCD's.
The fifth jumper: VBUS (pin 40) -> the breadboard's + rail. Move the LCD's VCC and the strand's power onto the rail too. Only 5V goes on it: the sensor stays on 3V3.
Flipper 1 (5V) -> the + rail. Not pin 9, 3V3: the LCD and strand need 5V."

  manual "Turn the power on" \
"On the Flipper: GPIO > 5V on GPIO > ON. The Pico starts and the last message appears."

  # ── Part 4: say something ──────────────────────────────────────────
  manual "Say something" \
"On the Flipper: Apps > Scripts > say. Add words (_ is a space, hold OK for a capital), add a picture, then Send to the Pico. 'Top or bottom row' picks the row you're writing; the top of the menu says which. It says 'Sent!' when the Pico answers. 'No answer' and a dark LCD? 5V on GPIO is off: GPIO > 5V on GPIO > ON. A script can't turn it on for you."

  explain "One wire, two jobs" \
"The same wire now carries two kinds of line. Each starts with a word that says what it is: SAY for the LCD, LIGHTS for the strand. The scroller reads the first word and hands the rest to the right part of the script. That's all a protocol is: an agreement about what the lines look like."

  manual "Change the lights" \
"On the Flipper: Apps > Scripts > lights. Up and Down to move, hold to keep going, OK to send. Each OK changes the strand straight away and the Flipper's LED blinks green. Try Rainbow, then Brightness... > 1. Back leaves the app. The message on the LCD stays as it was."

  manual "Put it away" \
"Turn 5V on GPIO off, take the Flipper's wires out and put them back in the Day 11 box, and only then plug the Pico's USB back in."

  cmd "Take main.py off again" \
"So the Pico goes back to doing nothing at power-up. Do this before any other project. An error here just means it wasn't installed." \
"$MPR rm :main.py"

  explain "Recap" \
"Two devices, three wires and an agreed speed is all a serial link needs. Ending each message with a new line tells the listener when it's whole, a first word tells it what kind of message it is, and an answer tells the sender it arrived. Day 13.5 does the same job with no wires at all: the Flipper pretends to be a keyboard."
}

dn_main "$@"
