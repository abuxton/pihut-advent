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

## Files

| File | Runs on | What it does |
|---|---|---|
| [`say.sh`](say.sh) | your computer | asks for the message, saves `message.txt`, copies it to the Pico, runs the scroller |
| [`scroller.py`](scroller.py) | the Pico | reads `message.txt`, swaps `/words` for emoticons, scrolls it, twinkles the strand |
| `message.txt` | both | your last message; ignored by git |

## If it doesn't work

1. **`ImportError: no module named 'pico_i2c_lcd'`:** the Day 12 libraries aren't on the Pico. Run `./let-it-glow/day12/teach.sh --from 14`.
2. **"No message yet":** `message.txt` isn't on the Pico. Run `say.sh` rather than `scroller.py` on its own.
3. **`could not enter raw repl` or the port is busy:** something else has the Pico, often another `mpremote` in another terminal. Stop it and try again.
4. **Boxes or the wrong pictures:** something else used the custom slots since. Run `say.sh` again; the scroller redraws all 8 each time it starts.
