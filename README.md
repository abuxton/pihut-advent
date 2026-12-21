# Let it Glow – Maker Advent Calendar (Raspberry Pi Pico H, MicroPython)

PiHutAdvent on pico from 2023, for my fun and profit.

Working through The Pi Hut's [12-day calendar](https://thepihut.com/pages/maker-advent-2023-guides), one box at a time.

| Day | Topic | New parts |
|---|---|---|
| [1](day01/README.md) | Let's Get Started | Pico H, 2× half breadboard, micro-USB cable |
| [2](day02/README.md) | Lighting LEDs | 15 mm red LED, 100 Ω resistor |
| [3](day03/README.md) | Incredible Inputs | 2× tactile buttons + caps |
| [4](day04/README.md) | Brilliant Bar Graphs | 5-segment bar graph, network resistor |
| [5](day05/README.md) | Switch the DIP | 5-way DIP switch |
| [6](day06/README.md) | See the RGB | 2× 10 mm addressable RGB LEDs |
| [7](day07/README.md) | Time to Slide | 45 mm slide potentiometer |
| [8](day08/README.md) | Rainbow Ring | 12-LED addressable RGB ring |
| [9](day09/README.md) | Ice Cold Coding | DHT20/AHT20 I2C temp & humidity sensor |
| [10](day10/README.md) | ULTRA Blinky | ~15-LED addressable string lights |
| [11](day11/README.md) | Merry Membrane | 1×4 membrane keypad |
| 12 | Dazzling Displays | 16×2 I2C LCD |

## How to follow along

Each day's folder has a `README.md`, the MicroPython scripts and a `teach.sh` lesson. The lesson is a do-nothing script: every step explains itself and shows the exact command, and **nothing runs unless you choose it**.

```bash
./day11/teach.sh --help       # what the lesson covers, modes, keys
./day11/teach.sh --list       # the steps, in order
./day11/teach.sh --dry-run    # read it all, run nothing
./day11/teach.sh              # step by step: [r]un / [m]anual / [s]kip / [q]uit
./day11/teach.sh --from 5     # resume at step 5
```

Setup (venv, `mpremote`, firmware) is covered in [Day 1](day01/README.md). The lesson framework is [`lib/do-nothing.sh`](lib/do-nothing.sh), which runs on macOS's built-in bash 3.2.

## References

- [Pi Hut daily guides](https://thepihut.com/pages/maker-advent-2023-guides)
- [Pico pinout](https://pico.pinout.xyz)
- [mpremote docs](https://docs.micropython.org/en/latest/reference/mpremote.html)
