#!/usr/bin/env bash
# Day 11 – Merry Membrane: a 1×4 membrane keypad
#   ./let-it-glow/day11/teach.sh --help      what's covered, modes, keys
#   ./let-it-glow/day11/teach.sh --dry-run   read the whole lesson, run nothing
#   ./let-it-glow/day11/teach.sh             do it, step by step
cd "$(dirname "$0")/../.." || exit 1
. lib/do-nothing.sh

DN_TITLE="Day 11 – Merry Membrane"
DN_DESC="A 1x4 membrane keypad, the Day 10 strand and the Day 2 block LED. Read four keys with Pin.PULL_DOWN, pass colours to a function, flash an LED for as long as a key is held, make one press mean one action with a state variable, and build a secret present list behind a passcode. Three extras: a key-driven light show, a passcode vault with lights, and a reaction game. WARNING: activity 3 and the vault extra flash."
MPR=".venv/bin/python -m mpremote"   # survives the repo folder moving; .venv/bin/mpremote does not
DAY="let-it-glow/day11"

show_and_run() { # file – print the file, then run it on the Pico
  echo "cat $DAY/$1; echo '--- running on the Pico ---'; $MPR run $DAY/$1"
}

dn_steps() {
  guide "https://thepihut.com/blogs/raspberry-pi-tutorials/let-it-glow-maker-advent-calendar-day-11-merry-membrane"

  # ── Part 1: the theory, with a brew ────────────────────────────────
  explain "What's in box #11" \
"A 1x4 membrane keypad (a flat, sticky-backed pad with four keys and a ribbon tail), a 5-way extra-long header strip to plug it into the breadboard, and five male-to-male jumper wires."

  explain "How the keypad works" \
"The ribbon has five wires. Pin 1 is shared by all four keys; pins 2 to 5 are one per key. Pressing a key joins pin 1 to that key's pin. Put 3.3 V on pin 1, set each GPIO with Pin.PULL_DOWN so it sits at 0, and a pressed key reads 1. It's four Day 3 buttons on a sticker. Bigger keypads have several row pins and need scanning; this one has one row, so it doesn't."

  explain "The keys aren't in order" \
"Keypad pin 2 is key 2, but pin 3 is key 1, pin 4 is key 4 and pin 5 is key 3. So key 1 is GP11, key 2 GP10, key 3 GP13 and key 4 GP12. The scripts match. Some keypads are wired the other way round; 00_key_finder.py tells you which GPIO each of yours is on."

  explain "Stopping a script: BOOTSEL or Ctrl+C" \
"As on Day 10, the looping scripts stop with Ctrl+C in the terminal or the BOOTSEL button on the Pico. pause() checks the button every 10 ms while it waits. Don't hold BOOTSEL while plugging the Pico in: that starts firmware mode."

  # ── Part 2: build the circuit ──────────────────────────────────────
  manual "Unplug the Pico" \
"Disconnect USB before changing anything."

  manual "Slider out, strand stays" \
"Take out the Day 10 slider and its three wires. Leave the strand exactly where it is: striped wire to VBUS (pin 40), middle to GP2 (pin 4), right to GND (pin 3)."

  manual "Fit the keypad" \
"Push the long header strip into the keypad's socket. It won't go all the way in: don't force it if there's a gap. Plug the other end into the breadboard roughly where the slider was. Pin 1 is on the left. The header only sits in the socket by friction, and pressing keys tugs the ribbon loose. Taping the ribbon to the desk helps. From activity 2 on, the scripts print 'keys 1 2 3 4: ...' on every change, so you can see which keys are getting through."

  manual "Wire the keypad" \
"Keypad pin 1 -> 3V3 OUT (physical pin 36).
Keypad pin 2 -> GP10 (physical pin 14).
Keypad pin 3 -> GP11 (physical pin 15).
Keypad pin 4 -> GP12 (physical pin 16).
Keypad pin 5 -> GP13 (physical pin 17)."

  manual "Bring back the block LED" \
"The Day 2 red block LED goes top left of the breadboard. The text side is the anode (+).
Resistor: from the anode's lane, across the centre gap.
Jumper: resistor -> GP6 (physical pin 9).
Jumper: cathode (-) -> GND (physical pin 8).
Day 2's 100 ohm resistor is ideal; anything up to about 330 ohm works, a little dimmer."

  manual "Check before you power up" \
"Keypad pin 1 is on 3V3 (pin 36), not VBUS. The strand's striped wire is still on pin 40. The LED's text side faces the resistor. Happy? Plug the USB cable back in."

  cmd "Is the Pico there?" \
"mpremote lists the USB serial devices it can see." \
"$MPR connect list"

  # ── Part 3: code ───────────────────────────────────────────────────
  cmd "Which key is which? (BOOTSEL or Ctrl+C to stop)" \
"Press keys 1 to 4 in turn. It prints the GPIO that went to 1 and what the guide calls that key. If they don't match, your keypad is wired differently: swap the pin numbers at the top of each script." \
"$(show_and_run 00_key_finder.py)"

  cmd "Activity 1: keypad test (BOOTSEL or Ctrl+C to stop)" \
"Four inputs with PULL_DOWN, checked in a loop. Press a key and it prints its number. Hold one: it prints again every 0.3 s. Activity 4 fixes that." \
"$(show_and_run 01_keypad_test.py)"

  cmd "Activity 2: colour selector (BOOTSEL or Ctrl+C to stop)" \
"blinky1(colour1, colour2) takes two colours as arguments: evens get the first, odds the second. Keys 1 to 3 pick a pair, key 4 turns the strand off. One function, four uses. DEBUG is on: every time a key goes up or down it prints 'keys 1 2 3 4: 0 1 0 0'. Press a key and its number stays 0? The Pico isn't seeing it: push the keypad header back into its socket and try again, no need to restart." \
"$(show_and_run 02_colour_selector.py)"

  cmd "Activity 3: push to flash (FLASHING, BOOTSEL or Ctrl+C to stop)" \
"A while loop inside the main loop keeps going for as long as its key is held. Each key sets a different flash time, from 1 second down to 0.05." \
"$(show_and_run 03_push_to_flash.py)"

  cmd "Activity 4: one press, one print (BOOTSEL or Ctrl+C to stop)" \
"state is 0 while waiting. A press prints and sets it to 1, and nothing more is read until key1.value() == key2.value() == key3.value() == key4.value() == 0: Python's chained comparison, true only when every key is up. Hold a key now: one print." \
"$(show_and_run 04_one_press_one_print.py)"

  cmd "Activity 5: the secret present list" \
"Each press is appended to the list userentry. Once it holds four, it's compared with passcode, [1, 2, 3, 4]. Right: the block LED lights and the list prints. appendkey() changes state, so it says global state; without that, it would make a new local variable." \
"$(show_and_run 05_secret_presents.py)"

  cmd "Extra: keypad light show (BOOTSEL or Ctrl+C to stop)" \
"1: candy cane, 2: twinkle, 3: rainbow, 4: off. Each animation draws one frame per loop, so the keys are read twenty times a second and a press changes the pattern straight away." \
"$(show_and_run 06_keypad_modes.py)"

  cmd "Extra: the present vault (FLASHING on a wrong code, BOOTSEL or Ctrl+C to stop)" \
"The passcode is 3, 1, 4, 1. Each press lights amber LEDs; right fills the strand green and lights the block LED; wrong flashes red. Three wrong and it locks for ten seconds. next_key() waits for a press and then a release, so one press is always one key." \
"$(show_and_run 07_present_vault.py)"

  cmd "Extra: whack-a-light (BOOTSEL or Ctrl+C to stop)" \
"After a random wait, one of four sections of the strand lights. Press its key as fast as you can. time.ticks_ms() and time.ticks_diff() time it. Five rounds, then your average." \
"$(show_and_run 08_reaction_game.py)"

  cmd "Turn everything off" \
"Addressable LEDs keep their last colour. This turns off the strand and the block LED." \
"$MPR exec \"from machine import Pin; from neopixel import NeoPixel; s=NeoPixel(Pin(2), 15); s.fill((0, 0, 0)); s.write(); Pin(6, Pin.OUT).value(0); print('All off')\""

  explain "If a key does nothing" \
"1) A key worked, then stopped: push the header back into the keypad socket; it works loose as you press keys. Check it first, every time.  2) No key works: keypad pin 1 must be on 3V3 OUT (pin 36), and the header pushed firmly into the keypad.  3) One key doesn't work: check its jumper; keypad pins 2 to 5 go to physical pins 14 to 17.  4) Wrong number: run 00_key_finder.py.  5) Keys fire on their own: each key pin needs Pin.PULL_DOWN.  6) Block LED dark: check each leg is in the same lane as its wire; the legs are close together and a jumper one hole out misses. Then turn it round, and check the resistor is on GP6 (pin 9)."

  # ── Part 4: save your work ─────────────────────────────────────────
  cmd "Commit today's work" \
"Save Day 11 in git. Check git status first so you know exactly what's going in." \
"git status --short && git add README.md let-it-glow/README.md let-it-glow/day11 && git commit -m 'Day 11: merry membrane'"

  explain "Day 11 recap" \
"A keypad is four buttons with a shared wire. PULL_DOWN holds the pins at 0, a press reads 1, and a state variable turns 'held' into 'pressed once'. Function arguments, nested while loops, lists and global. LEAVE EVERYTHING WHERE IT IS: tomorrow is the last box."
}

dn_main "$@"
