# Day 13.5 – The Flipper as a Keyboard (bonus)

**Box:** none, it's a bonus. The [Day 12](../day12/README.md) circuit on your computer's USB, plus a [Flipper Zero](https://flipper.net) and its USB cable. No wires between them.

Build a message on the Flipper, as on [Day 13](../day13/README.md), but plug it into your computer instead of the Pico. It pretends to be a USB keyboard and types [Day 12.5](../day12.5/README.md)'s `say.sh` command into your terminal.

**Tested in simulation, not yet on a real Flipper.** Written against the Flipper's standard firmware, 1.5.1.

## Lesson

```bash
./let-it-glow/day13.5/teach.sh --help      # what's covered, modes, keys
./let-it-glow/day13.5/teach.sh --dry-run   # read it all, run nothing
./let-it-glow/day13.5/teach.sh             # step by step
```

## Use it

1. **Put the app on the Flipper.** In qFlipper's File manager, drag [`type.js`](type.js) into `SD Card/apps/Scripts/`. Then close qFlipper: the Flipper can't be a keyboard while it's connected.
2. **Plug both in:** the Pico and the Flipper, each on its own USB cable to the computer.
3. **Open a terminal in the repo folder.** `./let-it-glow/day12.5/say.sh hi` should work from it.
4. **On the Flipper:** Apps > Scripts > `type`. The first time, a Mac may ask to allow the accessory, or open its Keyboard Setup Assistant: allow it, and close the assistant.
5. **Build a message**, click on the terminal, then choose **Type it**.

It presses Ctrl+C to stop the last scroll, waits a moment, and types:

```bash
./let-it-glow/day12.5/say.sh -- 'Merry Christmas /tree'
```

**It types into whatever window is in front.** It can't see your screen, so check the terminal is there, at a prompt, before you press Type it. Ctrl+C will stop anything else running in that terminal.

## Good to know

- The menu is Day 13's. `_` on the keyboard is a space, and hold OK for a capital.
- The message goes inside single quotes, so the shell doesn't act on `&`, `|` or `!`. Day 12.5's `say.sh` does everything after that, unchanged.
- Leaving the app (Back from the menu) turns the Flipper back into a Flipper.

## If it doesn't work

1. **Wrong symbols:** a keyboard sends key positions, not letters, and your computer decides what each one means. Change `layout` near the top of `type.js` to match your computer's keyboard setting. The Flipper's list is in `SD Card/badusb/assets/layouts`, with `en-UK.kl` for a British PC.
2. **"Not connected":** the cable is charge-only, the computer hasn't allowed the accessory, or qFlipper is still open.
3. **`no such file or directory: ./let-it-glow/day12.5/say.sh`:** the terminal isn't in the repo folder.
4. **Capitals and small letters swapped:** Caps Lock is on.
