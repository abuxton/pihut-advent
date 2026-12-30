# Pi Hut Maker Advent Calendars (Raspberry Pi Pico H, MicroPython)

PiHutAdvent on pico, for my fun and profit. The Pi Hut has made more than one 12-day Pico calendar, so each one gets its own folder.

| Calendar | Year | Folder | Status |
|---|---|---|---|
| [Let it Glow](https://thepihut.com/pages/maker-advent-2023-guides) | 2023 | [`let-it-glow/`](let-it-glow/README.md) | All 12 days done, plus bonuses |
| [12 Projects of Codemas](https://thepihut.com/pages/maker-advent-2022-guides) | 2022 | [`codemas/`](codemas/README.md) | Next December |

## In your browser

[`index.html`](index.html) links to a page for each Let it Glow day: the lesson, step by step, with a simulated Pico that runs its scripts. [`web/`](web/README.md) says how they're made, and [`web/player/`](web/player/README.md) how to use the simulator on another page.

## What's shared

These stay at the root so every calendar can use them:

- [`lib/do-nothing.sh`](lib/do-nothing.sh): the lesson framework. Runs on macOS's built-in bash 3.2.
- `.venv/`: the Python venv with `mpremote` (made in [Let it Glow Day 1](let-it-glow/day01/README.md)).
- `firmware/`: the MicroPython `.uf2` (downloaded, not committed).
- `tmp/`: scratch space, ignored by git.

## How to follow along

Each day's folder has a `README.md`, the MicroPython scripts and a `teach.sh` lesson. The lesson is a do-nothing script: every step explains itself and shows the exact command, and **nothing runs unless you choose it**. Lessons can be started from anywhere; they move to the repo root first.

```bash
./let-it-glow/day12/teach.sh --help       # what the lesson covers, modes, keys
./let-it-glow/day12/teach.sh --list       # the steps, in order
./let-it-glow/day12/teach.sh --dry-run    # read it all, run nothing
./let-it-glow/day12/teach.sh              # step by step: [r]un / [m]anual / [s]kip / [q]uit
./let-it-glow/day12/teach.sh --from 5     # resume at step 5
```

## References

- [Let it Glow guides (2023)](https://thepihut.com/pages/maker-advent-2023-guides)
- [12 Projects of Codemas guides (2022)](https://thepihut.com/pages/maker-advent-2022-guides)
- [Pico pinout](https://pico.pinout.xyz)
- [mpremote docs](https://docs.micropython.org/en/latest/reference/mpremote.html)
