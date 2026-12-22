# Day 1 – Let's Get Started

**Box:** Raspberry Pi Pico H, 2× half-size breadboard, micro-USB cable
**Guide:** [The Pi Hut – Day 1](https://thepihut.com/blogs/raspberry-pi-tutorials/let-it-glow-advent-calendar-day-1-lets-get-started)

Meet the Pico, flash MicroPython in BOOTSEL mode, and run your first scripts using nothing but the bare board.

## Lesson

```bash
./let-it-glow/day01/teach.sh --help      # what's covered, modes, keys
./let-it-glow/day01/teach.sh --dry-run   # read it all, run nothing
./let-it-glow/day01/teach.sh             # step by step
```

## Scripts

| Script | What it does |
|---|---|
| [`01_hello.py`](01_hello.py) | Guide: Hello World + simple maths |
| [`02_onboard_led.py`](02_onboard_led.py) | Guide: onboard LED on GPIO 25 |
| [`03_blink.py`](03_blink.py) | Blink the LED in a loop |
| [`04_board_info.py`](04_board_info.py) | Board, firmware, CPU speed, RAM, flash, unique ID |
| [`05_temperature.py`](05_temperature.py) | RP2040 internal temperature sensor (ADC 4) |
| [`06_breathe.py`](06_breathe.py) | PWM fade in/out of the LED |
| [`07_bootsel_button.py`](07_bootsel_button.py) | Use the BOOTSEL button as an input |

## Things learned along the way

- **`RPI-RP2` only exists in BOOTSEL mode.** Hold BOOTSEL while plugging in, or run `mpremote bootloader`. It's for installing firmware, not storage. You rarely need to eject it (`diskutil eject /Volumes/RPI-RP2`).
- **Listing files on the Pico:** `mpremote fs ls`. With a zsh *global* `ls` alias, type `mpremote fs \ls`.
- **What's running?** Plain `mpremote` connects without interrupting. Ctrl+C stops the program, Ctrl+D soft-resets, Ctrl+X leaves. Most other mpremote commands send Ctrl+C first. Timers keep running until you reset.
- **Run on boot:** `mpremote fs cp file.py :main.py`. Remove it with `mpremote fs rm :main.py`.
- **Listing pins:** `from machine import Pin; dir(Pin.board)` in the REPL. For the physical layout, see [pico.pinout.xyz](https://pico.pinout.xyz).
- **Moved the repo folder and `.venv/bin/pip` says "bad interpreter"?** A venv hard-codes its absolute path into its scripts. Recreate it with `python3 -m venv --clear .venv && .venv/bin/python -m pip install mpremote`. `.venv/bin/python -m mpremote` (as the lessons use) keeps working after a move.
