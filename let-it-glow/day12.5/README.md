# Day 12.5 – Say It on the Screen (bonus)

**Box:** none, it's a bonus. Same circuit as [Day 12](../day12/README.md).

Type a message on your computer and it scrolls across the Day 12 LCD, with Christmas emoticons. [`say.sh`](say.sh) asks for the message, saves it on the Pico as `message.txt` and runs [`scroller.py`](scroller.py), which reads the file and shows it.

## Lesson

```bash
./let-it-glow/day12.5/teach.sh --help      # what's covered, modes, keys
./let-it-glow/day12.5/teach.sh --dry-run   # read it all, run nothing
./let-it-glow/day12.5/teach.sh             # step by step
```

## Just say something

```bash
./let-it-glow/day12.5/say.sh                                   # asks for the message
./let-it-glow/day12.5/say.sh "Merry Christmas /tree"           # or give it one
./let-it-glow/day12.5/say.sh "Top row /star|bottom row /smile" # | splits the rows
./let-it-glow/day12.5/say.sh --emoticons                       # list the /words
./let-it-glow/day12.5/say.sh --save-only "..."                 # save, restart the Pico (for main.py)
./let-it-glow/day12.5/say.sh --dry-run "..."                   # show what it would do
```

BOOTSEL or Ctrl+C stops the scroll, and clears the screen and strand.

A row that fits in 16 characters sits still in the middle. A longer one scrolls, and comes back round after a short gap. The strand twinkles warm white while it runs.

## Emoticons

The LCD has 8 slots for your own characters, so there are 8. The first three are Day 12's.

| Type | Picture | | Type | Picture |
|---|---|---|---|---|
| `/tree` | Christmas tree | | `/bell` | bell |
| `/snow` (`/snowflake`) | snowflake | | `/heart` | heart |
| `/present` (`/gift`) | present | | `/cane` | candy cane |
| `/star` | star | | `/smile` | smiley face |

- `//` gives a plain `/`. A `/word` that isn't on the list stays as typed.
- Upper or lower case both work: `/Tree` is a tree.

**Draw your own.** Each picture in `EMOTICONS` in `scroller.py` is 8 numbers, one per row of dots, 5 dots wide: `0b00100` lights the middle dot. Put its name in `ORDER` in place of one of the 8. `say.sh --emoticons` reads the list from `scroller.py`, so it picks up your change.

## What the LCD can show

Plain ASCII (English letters, numbers, punctuation) and the 8 emoticons. Anything else (`£`, `é`, phone emoji) becomes `?`. The LCD's built-in font also shows `\` as `¥` and `~` as an arrow.

## Run it without the computer

MicroPython runs `main.py` at power-up. Copy the scroller there and the Pico shows your message on its own, from any USB plug or power bank:

```bash
.venv/bin/python -m mpremote cp let-it-glow/day12.5/scroller.py :main.py + reset
./let-it-glow/day12.5/say.sh --save-only "New message /bell"   # change it later
.venv/bin/python -m mpremote rm :main.py                        # take it off again
```

mpremote can still connect while `main.py` runs: it stops it first. **Take `main.py` off before you start another project**, or the scroller will start every time you plug the Pico in.

## Say it from a Flipper Zero

[`flipper/say.js`](flipper/say.js) does `say.sh`'s job with no computer: build the message on the Flipper, send it down two wires, and `scroller.py` saves it as `message.txt` and shows it. It needs only the Flipper and an SD card, on the standard firmware (written against 1.5.1). **Tested in simulation, not yet on a real Flipper and Pico.**

**1. Put the new scroller on the Pico**, over its own USB, as `main.py` so it starts by itself:

```bash
.venv/bin/python -m mpremote cp let-it-glow/day12.5/scroller.py :main.py + reset
```

**2. Put the app on the Flipper.** In qFlipper's File manager, drag `flipper/say.js` into `SD Card/apps/Scripts/`.

**3. Unplug the Pico's USB, then wire it up.** The Day 12 circuit stays as it is.

| Flipper | Pico | What for |
|---|---|---|
| 13 (TX) | GP1 (pin 2) | messages to the Pico |
| 14 (RX) | GP0 (pin 1) | the Pico's answer |
| 11 (GND) | GND (pin 38, with the LCD's) | always needed |
| 1 (5V) | VBUS (pin 40, with the LCD's) | power, **only when the Pico's USB is unplugged** |

- **Never have the Flipper's 5V wire and the Pico's USB connected together:** that joins two power supplies.
- **Use 5V, not the Flipper's 3V3.** The LCD and strand take their power from VBUS, and 3V3 into VSYS runs the Pico but leaves VBUS, and so both of them, dead.
- To try it first without the power wire, leave pin 1 off and power the Pico from its USB as usual.

**4. Turn the power on:** on the Flipper, GPIO > 5V on GPIO > ON. It stays on when you leave that menu. The last message appears on the LCD.

**5. Say something:** Apps > Scripts > `say`. The message builds up along the top of the menu.

| Menu | Does |
|---|---|
| Add words | the keyboard. `_` is a space; hold OK for a capital |
| Add picture or symbol | the 8 emoticons, and `! ? . , ' - : &`, which the keyboard hasn't got |
| Send to the Pico | sends it, and says if the Pico answered |
| Start the bottom row | the `\|` |
| Undo last piece, Clear message | fix a mistake |

Back returns to the menu, and from the menu leaves the app. Turn 5V on GPIO off when you've finished.

**"No answer"?** `scroller.py` isn't running (pressing BOOTSEL stops it until the next restart), it's the old version, or 13 and 14 are swapped.

While it runs, `scroller.py` keeps GP0 and GP1 for itself, so if you use a `boot.py` that puts the REPL on those pins, `mpremote` can't get in through the Flipper. Use the Pico's own USB.

## Files

| File | Runs on | What it does |
|---|---|---|
| [`say.sh`](say.sh) | your computer | asks for the message, saves `message.txt`, copies it to the Pico, runs the scroller |
| [`scroller.py`](scroller.py) | the Pico | reads `message.txt`, swaps `/words` for emoticons, scrolls it, twinkles the strand |
| [`flipper/say.js`](flipper/say.js) | a Flipper Zero | does `say.sh`'s job without the computer |
| `message.txt` | both | your last message; ignored by git |

## If it doesn't work

1. **`ImportError: no module named 'pico_i2c_lcd'`:** the Day 12 libraries aren't on the Pico. Run `./let-it-glow/day12/teach.sh --from 14`.
2. **"No message yet":** `message.txt` isn't on the Pico. Run `say.sh` rather than `scroller.py` on its own.
3. **`could not enter raw repl` or the port is busy:** something else has the Pico, often another `mpremote` in another terminal. Stop it and try again.
4. **Boxes or the wrong pictures:** something else used the custom slots since. Run `say.sh` again; the scroller redraws all 8 each time it starts.
