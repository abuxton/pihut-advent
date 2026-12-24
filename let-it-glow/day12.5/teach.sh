#!/usr/bin/env bash
# Day 12.5 – Say It on the Screen: a bonus, your own message scrolling on the Day 12 LCD
#   ./let-it-glow/day12.5/teach.sh --help      what's covered, modes, keys
#   ./let-it-glow/day12.5/teach.sh --dry-run   read the whole lesson, run nothing
#   ./let-it-glow/day12.5/teach.sh             do it, step by step
cd "$(dirname "$0")/../.." || exit 1
. lib/do-nothing.sh

DN_TITLE="Day 12.5 – Say It on the Screen (bonus)"
DN_DESC="A bonus after the last box, on the Day 12 circuit. Type a message on your computer; say.sh saves it as a file on the Pico and runs scroller.py, which reads it and scrolls it on the LCD. /tree, /snow, /present and friends turn into Christmas emoticons, and | splits the message over two rows. Then make it run on its own from a USB plug, with main.py."
MPR=".venv/bin/python -m mpremote"   # survives the repo folder moving; .venv/bin/mpremote does not
DAY="let-it-glow/day12.5"

dn_steps() {
  # ── Part 1: the idea ───────────────────────────────────────────────
  explain "What this is" \
"Day 12's scrolling text, but you choose the words without editing any code. Two halves: say.sh runs on your computer and asks for a message; scroller.py runs on the Pico and shows it. In between, the message is saved on the Pico as a file, message.txt."

  explain "Files on the Pico" \
"The Pico has a little filesystem, like a tiny USB stick. Day 9 and Day 12 put libraries on it with mpremote cp. Today a text file goes on it the same way, and scroller.py opens it with open('message.txt') and reads it, just as Python would on your computer. Change the file and the next run shows the new message: no code changes."

  explain "Emoticons" \
"Day 12's extra drew a tree, a snowflake and a present with custom_char(). The LCD has 8 slots, so there are 8 here: tree, snow, present, star, bell, heart, cane and smile. Type a slash and the name, /tree, and scroller.py swaps it for the picture. /gift and /snowflake work too, and // gives a plain slash. A /word it doesn't know stays as typed."

  explain "Plain ASCII only" \
"The LCD has its own built-in font of English letters, numbers and punctuation, plus your 8 pictures. Anything else, like £, é or a phone emoji, comes out as '?'. Two odd ones: the LCD's font shows a backslash as ¥ and a ~ as an arrow."

  # ── Part 2: check the kit ──────────────────────────────────────────
  manual "Same circuit as Day 12" \
"Nothing to change. The LCD on GND (pin 38), VBUS (pin 40), GP14 (pin 19) and GP15 (pin 20), and the strand still on VBUS, GP2 and GND. The temperature sensor can stay; it isn't used."

  cmd "Are the LCD libraries still on the Pico?" \
"scroller.py needs lcd_api.py and pico_i2c_lcd.py from Day 12. This lists the Pico's files and looks for them. Missing? Run Day 12's steps 14 and 15 (./let-it-glow/day12/teach.sh --from 14)." \
"$MPR ls | grep -E 'lcd_api|pico_i2c_lcd' || echo 'Not there: run ./let-it-glow/day12/teach.sh --from 14'"

  # ── Part 3: say something ──────────────────────────────────────────
  cmd "Which emoticons are there?" \
"say.sh reads the list straight out of scroller.py, so it's always right, even after you add your own." \
"./$DAY/say.sh --emoticons"

  cmd "Say something (BOOTSEL or Ctrl+C to stop)" \
"It shows the emoticons, asks for your message, saves it to $DAY/message.txt, copies it to the Pico and runs scroller.py. Try: Merry Christmas /tree /star. Short messages sit still in the middle of the row; longer ones scroll. The strand twinkles along." \
"./$DAY/say.sh"

  cmd "Two rows (BOOTSEL or Ctrl+C to stop)" \
"A | splits the message: before it is the top row, after it the bottom. Each row scrolls on its own if it's too long, or sits still if it fits." \
"./$DAY/say.sh 'Merry Christmas /tree and a Blinky New Year /star|/snow /present /bell /heart /cane /smile'"

  # ── Part 4: on its own ─────────────────────────────────────────────
  explain "main.py: run without the computer" \
"When the Pico powers up, MicroPython looks for a file called main.py and runs it. Copy scroller.py onto the Pico as main.py and it starts on its own, from any USB plug or power bank, with no computer. message.txt is already there. mpremote can still talk to it: connecting stops main.py first."

  cmd "Install it as main.py (optional)" \
"Copy scroller.py to the Pico as main.py, then reset so it starts straight away, as it will at every power-up." \
"$MPR cp $DAY/scroller.py :main.py + reset"

  cmd "Change the message while it's installed" \
"--save-only copies the new message across and resets the Pico, and main.py picks it up. No scroller.py run from here." \
"./$DAY/say.sh --save-only"

  cmd "Take main.py off again" \
"Remove main.py (an error here just means it wasn't installed) so the Pico goes back to doing nothing at power-up, then turn the screen and strand off. Do this before you start Codemas, or any other project." \
"$MPR rm :main.py; $MPR exec \"from machine import Pin, I2C; from neopixel import NeoPixel; from pico_i2c_lcd import I2cLcd; s=NeoPixel(Pin(2), 15); s.fill((0, 0, 0)); s.write(); l=I2cLcd(I2C(1, sda=Pin(14), scl=Pin(15)), 0x27, 2, 16); l.clear(); l.backlight_off(); print('main.py gone, all off')\""

  # ── Part 5: from a Flipper Zero (optional) ─────────────────────────
  explain "Say it from a Flipper Zero (optional)" \
"No Flipper? Skip to the commit step. flipper/say.js is say.sh again, but running on the Flipper: it sends 'SAY your message' down a wire, and scroller.py, which listens while it scrolls, saves it, shows it and answers SAID. That's a serial port, or UART: one wire each way, and both ends agree on the speed (115200)."

  cmd "Put the scroller on as main.py" \
"With no computer to start it, the scroller has to start itself." \
"$MPR cp $DAY/scroller.py :main.py + reset"

  manual "Put the app on the Flipper" \
"In qFlipper's File manager, drag $DAY/flipper/say.js into SD Card/apps/Scripts/."

  manual "Wire the Flipper" \
"Unplug the Pico's USB first, and leave it unplugged: the Flipper's 5V and the Pico's USB must never be connected together.
Flipper 13 (TX) -> GP1 (pin 2).
Flipper 14 (RX) -> GP0 (pin 1).
Flipper 11 (GND) -> GND (pin 38), with the LCD's.
Flipper 1 (5V) -> VBUS (pin 40), with the LCD's. Not 3V3: the LCD and strand need VBUS."

  manual "Say something from the Flipper" \
"GPIO > 5V on GPIO > ON: your last message appears. Then Apps > Scripts > say. Add words (_ is a space), add a picture, Send to the Pico. When you've finished: 5V on GPIO off, take the Flipper's wires out, and only then plug the Pico's USB back in. To take main.py off, run the 'Take main.py off again' step."

  # ── Part 6: save your work ─────────────────────────────────────────
  cmd "Commit the bonus" \
"Save Day 12.5 in git. message.txt is ignored, so your messages stay out." \
"git status --short && git add README.md let-it-glow/README.md let-it-glow/day12.5 && git commit -m 'Day 12.5: say it on the screen'"

  explain "Recap" \
"A file on the Pico carries the message from your computer to your code, so changing the words needs no programming. A loop over the characters turns /words into the 8 custom characters. main.py makes it run at power-up. Want a different emoticon? Draw it in EMOTICONS in scroller.py and put its name in ORDER, in place of one of the 8."
}

dn_main "$@"
