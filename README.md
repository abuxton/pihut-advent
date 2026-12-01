# Let it Glow – Maker Advent Calendar (Raspberry Pi Pico H, MicroPython)

PiHutAdvent on pico from 2023, for my fun and profit.

Working through The Pi Hut's 12-day calendar: https://thepihut.com/pages/maker-advent-2023-guides

| Day | Topic | New parts |
|---|---|---|
| 1 | Let's Get Started | Pico H, 2x half breadboard, micro-USB cable |
| 2 | Lighting LEDs | 15mm red LED, 100Ω resistor |
| 3 | Incredible Inputs | 2x tactile buttons + caps |
| 4 | Brilliant Bar Graphs | 5-segment bar graph, network resistor |
| 5 | Switch the DIP | 5-way DIP switch |
| 6 | See the RGB | 2x 10mm addressable RGB LEDs |
| 7 | Time to Slide | 45mm slide potentiometer |
| 8 | Rainbow Ring | 12-LED addressable RGB ring |
| 9 | Ice Cold Coding | DHT20/AHT20 I2C temp & humidity sensor |
| 10 | ULTRA Blinky | ~15-LED addressable string lights |
| 11 | Merry Membrane | 1x4 membrane keypad |
| 12 | Dazzling Displays | 16x2 I2C LCD |

## How this repo teaches: do-nothing scripts
Each day has a `dayNN/teach.sh` that walks you through the lesson. Every step explains itself and shows the exact command. **Nothing runs unless you choose it.**

```bash
./day01/teach.sh --help       # what the lesson covers, modes, keys, examples
./day01/teach.sh --list       # the steps, in execution order
./day01/teach.sh --dry-run    # read the whole lesson: explanations + commands, nothing executed
./day01/teach.sh              # stepped: each command waits for [r]un / [m]anual / [s]kip / [q]uit
./day01/teach.sh --from 14    # resume at step 14
```

Step kinds: **explain** (read), **manual** (you do it by hand, like plugging in USB), **command** (a shell command).
The framework is `lib/do-nothing.sh`. It runs on macOS's built-in bash 3.2.

## Day 1 – exploring the Pico
| Script | What it does |
|---|---|
| `01_hello.py` | Guide: Hello World + simple maths |
| `02_onboard_led.py` | Guide: onboard LED on GPIO 25 |
| `03_blink.py` | Blink the LED in a loop |
| `04_board_info.py` | Board, firmware, CPU speed, RAM, flash, unique ID |
| `05_temperature.py` | RP2040 internal temperature sensor (ADC 4) |
| `06_breathe.py` | PWM fade in/out of the LED |
| `07_bootsel_button.py` | Use the BOOTSEL button as an input |


### references
- https://pico.pinout.xyz/
