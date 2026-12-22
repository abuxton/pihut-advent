#!/usr/bin/env bash
# Day 1 – Let's Get Started: meet the Raspberry Pi Pico H
#   ./let-it-glow/day01/teach.sh --list      see the steps in order
#   ./let-it-glow/day01/teach.sh --dry-run   read the whole lesson, run nothing
#   ./let-it-glow/day01/teach.sh             do it, step by step
cd "$(dirname "$0")/../.." || exit 1
. lib/do-nothing.sh

DN_TITLE="Day 1 – Let's Get Started"
DN_DESC="Meet the Raspberry Pi Pico H: set up a Python venv with mpremote, flash MicroPython in BOOTSEL mode, then run your first scripts (LED, board info, temperature, PWM, BOOTSEL as a button) and try the REPL."
MPY_VERSION="v1.29.0"
MPY_UF2="RPI_PICO-20260824-${MPY_VERSION}.uf2"
MPY_URL="https://micropython.org/resources/firmware/${MPY_UF2}"
MPR=".venv/bin/python -m mpremote"   # survives the repo folder moving; .venv/bin/mpremote does not

dn_steps() {
  guide "https://thepihut.com/blogs/raspberry-pi-tutorials/let-it-glow-advent-calendar-day-1-lets-get-started"

  # ── Part 1: your computer ──────────────────────────────────────────
  explain "What's in box #1" \
"A Raspberry Pi Pico H, two breadboards and a micro-USB cable. The Pico is a microcontroller: a tiny computer that runs ONE program, with no operating system. It has an RP2040 chip (2 cores, 133 MHz, 264 KB RAM, 2 MB flash) and 26 GPIO pins you can wire things to. The 'H' means the headers come pre-soldered."

  manual "Seat the Pico in the breadboard" \
"Push the Pico into the first breadboard with the USB port at the end marked '1'. Press firmly until the black plastic sits flat on the breadboard. Then clip the second breadboard on, with the numbers running the same way."

  cmd "Check you have Python 3" \
"We'll use a small Python tool, mpremote, to talk to the Pico from the terminal." \
"python3 --version"

  cmd "Create a virtual environment" \
"A venv is a private Python install inside this project folder (.venv/), so the tools we add don't affect the rest of your system. --clear empties any existing .venv first. That matters because a venv writes its own absolute path into its scripts: move or rename the project folder and .venv/bin/pip breaks with 'bad interpreter'. The fix is always to recreate it. It's also why these lessons run '.venv/bin/python -m mpremote', which keeps working after a move." \
"python3 -m venv --clear .venv"

  cmd "Install mpremote" \
"mpremote is MicroPython's official command-line tool. It can run a file on the Pico, copy files to it, or give you a live Python prompt (the REPL)." \
".venv/bin/python -m pip install --upgrade mpremote && $MPR version"

  # ── Part 2: firmware ───────────────────────────────────────────────
  explain "What is firmware, and what is BOOTSEL?" \
"A new Pico doesn't understand Python yet. We copy the MicroPython 'firmware' onto it once. If you hold down the BOOTSEL button while plugging it in, the Pico appears as a USB drive called RPI-RP2. Copy a .uf2 file onto that drive and the Pico installs it and restarts. You can't break it this way, because BOOTSEL mode is built into the chip's ROM."

  manual "Enter BOOTSEL mode" \
"Unplug the Pico. Hold down the white BOOTSEL button, plug in the USB cable, then let go of the button."

  cmd "See the Pico appear as a drive" \
"INFO_UF2.TXT is a small text file in which the Pico's bootloader describes itself." \
"ls /Volumes/RPI-RP2 && cat /Volumes/RPI-RP2/INFO_UF2.TXT"

  cmd "Download the MicroPython firmware" \
"This downloads the official build for the plain Pico (not the Pico W) from micropython.org and saves it in firmware/." \
"mkdir -p firmware && curl -fL -o firmware/$MPY_UF2 $MPY_URL && ls -lh firmware/"

  cmd "Check the file really is a UF2" \
"Every UF2 file starts with the 4 bytes 'UF2\\n'. If you see an HTML page instead, the download went wrong." \
"head -c 4 firmware/$MPY_UF2 | xxd"

  cmd "Flash it!" \
"Copying the file to the drive is the whole install. The drive vanishes as the Pico reboots into MicroPython. macOS may warn that the disk wasn't ejected properly; that's expected." \
"cp firmware/$MPY_UF2 /Volumes/RPI-RP2/"

  cmd "Find the Pico's serial port" \
"MicroPython now shows up as a USB serial device. mpremote finds it for you automatically." \
"sleep 3; ls /dev/cu.usbmodem*; $MPR connect list"

  # ── Part 3: run some code ──────────────────────────────────────────
  explain "How 'mpremote run' works" \
"'mpremote run file.py' sends a file from your computer to the Pico's RAM and runs it there. It doesn't save the file on the Pico. Anything the code prints shows up in your terminal. For scripts that loop forever, press Ctrl+C to stop them. Read each .py file in let-it-glow/day01/ before you run it."

  cmd "Hello, world" \
"Your first MicroPython program: print() and some maths, running on the Pico." \
"cat let-it-glow/day01/01_hello.py; echo '--- running ---'; $MPR run let-it-glow/day01/01_hello.py"

  cmd "Turn on the onboard LED" \
"Pin(25, Pin.OUT) makes GPIO 25, which is wired to the small green LED, an output pin. value(1) sets it HIGH, so the LED turns on." \
"cat let-it-glow/day01/02_onboard_led.py; echo '--- running ---'; $MPR run let-it-glow/day01/02_onboard_led.py"

  cmd "Learn about your board" \
"The sys, os, gc and machine modules tell you about the chip, firmware, memory and storage." \
"$MPR run let-it-glow/day01/04_board_info.py"

  cmd "Blink (Ctrl+C to stop)" \
"A while True loop with toggle() and sleep() is the 'hello world' of hardware." \
"cat let-it-glow/day01/03_blink.py; echo '--- running: Ctrl+C to stop ---'; $MPR run let-it-glow/day01/03_blink.py"

  cmd "Read the chip's own thermometer (Ctrl+C to stop)" \
"The RP2040 has a temperature sensor on ADC channel 4. read_u16() returns 0 to 65535. We turn that into a voltage, then use the formula from the RP2040 datasheet to get °C. Put your finger on the chip and watch the number rise." \
"$MPR run let-it-glow/day01/05_temperature.py"

  cmd "Make the LED breathe with PWM (Ctrl+C to stop)" \
"PWM switches the pin on and off very quickly. The fraction of time it is on (the duty cycle) sets how bright the LED looks." \
"cat let-it-glow/day01/06_breathe.py; echo '--- running: Ctrl+C to stop ---'; $MPR run let-it-glow/day01/06_breathe.py"

  cmd "Use BOOTSEL as a button (Ctrl+C to stop)" \
"Once MicroPython is running, rp2.bootsel_button() reads the BOOTSEL button, so you get a free input." \
"$MPR run let-it-glow/day01/07_bootsel_button.py"

  manual "Try the REPL yourself" \
"In another terminal run:  .venv/bin/mpremote
You now have a live Python prompt on the Pico. Try:
  from machine import Pin
  led = Pin(25, Pin.OUT)
  led.toggle()
Press Ctrl+X to leave."

  explain "Day 1 recap" \
"You installed MicroPython firmware, learned what the BOOTSEL and REPL are, ran scripts with mpremote, and used an output pin, PWM, the ADC and an input. Tomorrow: real LEDs on the breadboard."
}

dn_main "$@"
