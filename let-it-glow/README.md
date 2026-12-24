# Let it Glow – Maker Advent Calendar 2023

The Pi Hut's [Let it Glow](https://thepihut.com/pages/maker-advent-2023-guides) calendar: 12 days of lights and inputs on a Raspberry Pi Pico H, in MicroPython.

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
| [12](day12/README.md) | Dazzling Displays | 16×2 I2C LCD |
| [12.5](day12.5/README.md) | Say It on the Screen (bonus) | none: type a message, it scrolls on the LCD with `/tree`-style emoticons |
| [13](day13/README.md) | Say It from a Flipper Zero (bonus) | Flipper Zero, over serial: no computer needed, and the strand's lights from the pad |
| [13.5](day13.5/README.md) | The Flipper as a Keyboard (bonus) | Flipper Zero, over USB: it types the Day 12.5 command |

Run the lessons from the repo root:

```bash
./let-it-glow/day12/teach.sh --help       # what the lesson covers, modes, keys
./let-it-glow/day12/teach.sh --list       # the steps, in order
./let-it-glow/day12/teach.sh --dry-run    # read it all, run nothing
./let-it-glow/day12/teach.sh              # step by step: [r]un / [m]anual / [s]kip / [q]uit
./let-it-glow/day12/teach.sh --from 5     # resume at step 5
```

Setup (venv, `mpremote`, firmware) is covered in [Day 1](day01/README.md).
