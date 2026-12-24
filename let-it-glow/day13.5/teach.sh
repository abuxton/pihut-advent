#!/usr/bin/env bash
# Day 13.5 – The Flipper as a Keyboard: a bonus, a Flipper Zero that types say.sh for you
#   ./let-it-glow/day13.5/teach.sh --help      what's covered, modes, keys
#   ./let-it-glow/day13.5/teach.sh --dry-run   read the whole lesson, run nothing
#   ./let-it-glow/day13.5/teach.sh             do it, step by step
cd "$(dirname "$0")/../.." || exit 1
. lib/do-nothing.sh

DN_TITLE="Day 13.5 – The Flipper as a Keyboard (bonus)"
DN_DESC="A bonus: Day 13 with no wires. The Flipper plugs into your computer and pretends to be a USB keyboard. Build a message on it, and type.js types Day 12.5's say.sh command into your terminal, which sends it to the Pico."
DAY="let-it-glow/day13.5"

dn_steps() {
  # ── Part 1: the idea ───────────────────────────────────────────────
  explain "What this is" \
"Day 13's menu, but the message takes a different road. The Flipper tells your computer it's a USB keyboard, types the say.sh command from Day 12.5 and presses Enter. say.sh then does what it always does."

  explain "A keyboard sends keys, not letters" \
"It says 'the key next to L, with shift', and the computer looks up what that means on the keyboard it thinks you have. So the Flipper has to guess the same keyboard. If symbols come out wrong, change layout near the top of type.js."

  explain "Why the quotes" \
"To a shell, & and | are instructions. type.js puts your message in single quotes so the shell passes it on untouched. The one thing single quotes can't hold is a single quote, so Don't becomes 'Don'\\''t': close the quotes, add an escaped one, open them again."

  # ── Part 2: get ready ──────────────────────────────────────────────
  manual "Put the app on the Flipper" \
"In qFlipper's File manager, drag $DAY/type.js into SD Card/apps/Scripts/. Then close qFlipper: the Flipper can't be a keyboard while it's connected."

  manual "Plug both in" \
"The Pico, with the Day 12 circuit, and the Flipper, each on its own USB cable to the computer. Take off any Day 13 wires between them first, and put them back in the Day 11 box. If 5V on GPIO is still on from Day 13, turn it off: GPIO > 5V on GPIO > OFF."

  cmd "Does say.sh work without the Flipper?" \
"Get this right first, then add the Flipper. BOOTSEL or Ctrl+C stops the scroll." \
"./let-it-glow/day12.5/say.sh 'Hello /smile'"

  # ── Part 3: type something ─────────────────────────────────────────
  manual "Open a second terminal" \
"In the repo folder, at an empty prompt. Not this one: the Flipper presses Ctrl+C first, which would stop this lesson."

  manual "Type something from the Flipper" \
"On the Flipper: Apps > Scripts > type. If your computer asks, allow the accessory, and close the Keyboard Setup Assistant if a Mac opens it. Build a message, click on the second terminal, then choose Type it. It types into whatever window is in front, so check first."

  explain "Recap" \
"USB devices say what they are, and the computer believes them. That's handy here, and it's also why you shouldn't plug in a USB stick you found in a car park."
}

dn_main "$@"
