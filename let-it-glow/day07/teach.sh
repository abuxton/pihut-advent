#!/usr/bin/env bash
# Day 7 – Time to Slide: an analogue input that controls the RGB LEDs
#   ./let-it-glow/day07/teach.sh --help      what's covered, modes, keys
#   ./let-it-glow/day07/teach.sh --dry-run   read the whole lesson, run nothing
#   ./let-it-glow/day07/teach.sh             do it, step by step
cd "$(dirname "$0")/../.." || exit 1
. lib/do-nothing.sh

DN_TITLE="Day 7 – Time to Slide"
DN_DESC="Add a 45 mm slide potentiometer alongside the Day 6 RGB LEDs. Learn the difference between digital and analogue inputs, how a potentiometer divides a voltage, and how the Pico's ADC turns that voltage into a number from 0 to 65535. In code: ADC and read_u16(), comparing ranges with if/elif, scaling a reading to 0-255 with round(), and using a reading as a time delay. Three extras: a calibrated, smoothed dimmer, a colour dial across both LEDs, and a cross-fade between them. WARNING: Activity 4 flashes, very fast at one end."
MPR=".venv/bin/python -m mpremote"   # survives the repo folder moving; .venv/bin/mpremote does not
DAY="let-it-glow/day07"

show_and_run() { # file – print the file, then run it on the Pico
  echo "cat $DAY/$1; echo '--- running on the Pico ---'; $MPR run $DAY/$1"
}

dn_steps() {
  guide "https://thepihut.com/blogs/raspberry-pi-tutorials/let-it-glow-maker-advent-calendar-day-7-time-to-slide"

  # ── Part 1: the theory, with a brew ────────────────────────────────
  explain "What's in box #7" \
"A 45 mm slide potentiometer, a cap for it and three male-to-male jumper wires. The Day 6 RGB LEDs stay exactly where they are: the slider will control them."

  explain "Digital vs analogue" \
"Every input so far was DIGITAL: a button or switch is 0 or 1, nothing in between. A slider is ANALOGUE: it can be anywhere along its track, so it gives a whole range of values. The Pico reads that with its ADC, an Analogue to Digital Converter, which turns a voltage into a number."

  explain "How a potentiometer works" \
"A potentiometer (pot) is a resistor, 10,000 ohms on this one, with a third contact, the wiper, that slides along it. Put 3.3 V across the two ends and the wiper picks off a voltage somewhere between 0 V and 3.3 V, depending on where you slide it. That's called a voltage divider. The wiper goes to an ADC pin, and the Pico measures it."

  explain "Reading the ADC" \
"The Pico's ADC is 12-bit, so it really measures 0 to 4095. MicroPython's read_u16() scales that to 0 to 65535, the same range on every board. Expect it to jitter a little and not quite reach 0 or 65535 at the ends: that's normal for a real slider, and one of the extras shows how to tidy it up."

  explain "Pins for today, and a 5 V warning" \
"Only three pins on the Pico can read analogue: GP26, GP27 and GP28 (physical pins 31, 32 and 34). Today's wiper goes to GP28, pin 34. The slider's other legs go to 3V3 OUT (pin 36) and GND (pin 28).
WARNING: since Day 6 the breadboard's red rail carries 5 V from VBUS. Wire the slider's power leg straight to pin 36, NOT to the red rail. 5 V on an ADC pin can damage the Pico."

  # ── Part 2: build the circuit ──────────────────────────────────────
  manual "Unplug the Pico" \
"Disconnect USB before changing anything. Leave both RGB LEDs and their wires where they are."

  manual "Place the slider" \
"The slider is too long for one breadboard, so it straddles the two breadboards you joined on Day 1. Put it with its two legs at the back and its single leg at the front. Push it in gently and evenly, then press the cap onto the lever."

  manual "Wire the slider" \
"Single front leg -> GND (physical pin 28).
Top-left leg -> 3V3 OUT (physical pin 36). Straight to the Pico, NOT the red rail.
Top-right leg -> GP28 (physical pin 34)."

  manual "Check before you power up" \
"Trace the three slider wires: pin 28 (GND), pin 36 (3.3 V), pin 34 (GP28). Nothing from the slider touches the red 5 V rail. The LEDs are unchanged: data on GP2 and GP5, 5 V and GND from the rails. Happy? Plug the USB cable back in."

  cmd "Is the Pico there?" \
"mpremote lists the USB serial devices it can see." \
"$MPR connect list"

  cmd "Test the slider: one reading" \
"Push the slider fully to one end, press [r], then try the other end and the middle. Expect a small number at one end, about 65000 at the other, and something in between. Stuck near the middle whatever you do? The wiper isn't on GP28. Always about 65000? The GND leg isn't connected." \
"$MPR exec \"from machine import ADC, Pin; print('GP28 reads', ADC(Pin(28)).read_u16(), 'of 65535')\""

  # ── Part 3: code ───────────────────────────────────────────────────
  cmd "Activity 1: watch the readings (Ctrl+C to stop)" \
"ADC(Pin(28)) sets up GP28 as an analogue input. read_u16() reads it. Slide slowly from end to end and watch the numbers follow. Note the lowest and highest you see: you'll want them for the first extra." \
"$(show_and_run 01_read_slider.py)"

  cmd "Activity 2: a colour changer (Ctrl+C to stop)" \
"The 0 to 65535 range is split into three bands with if and elif: up to 20000 is red, 20000 to 40000 is amber, and 40000 and over is green. Like a traffic light, with Day 6's GRB colours." \
"$(show_and_run 02_colour_changer.py)"

  cmd "Activity 3: a dimmer (Ctrl+C to stop)" \
"The LED wants 0 to 255 but the slider gives 0 to 65535. Multiply by 255/65535 to scale it down, and round() to get a whole number. For example, 40249 x 0.00389 = 156.6, which rounds to 157." \
"$(show_and_run 03_fader.py)"

  cmd "Activity 4: flash speed (FAST FLASHING, Ctrl+C to stop)" \
"Dividing the reading by 65000 gives a delay from about 0 to 1 second, and time.sleep() uses it. Each flash is a random colour. Start with the slider at the slow end: at the other end it flashes very fast." \
"$(show_and_run 04_flash_speed.py)"

  cmd "Extra: a dimmer that really turns off (Ctrl+C to stop)" \
"Fixes Activity 3's niggles. It averages 8 readings to smooth out jitter, and has dead zones at each end: anything below LOW counts as off and anything above HIGH as full. Set LOW and HIGH from the numbers you saw in Activity 1. It only updates when the level actually changes." \
"$(show_and_run 05_calibrated.py)"

  cmd "Extra: a colour dial on both LEDs (Ctrl+C to stop)" \
"The slider picks a point on the colour wheel from Day 6's rainbow, with the ORDER fix so colours are ordinary RGB. LED 2 always shows the opposite colour to LED 1." \
"$(show_and_run 06_colour_dial.py)"

  cmd "Extra: cross-fade between the LEDs (Ctrl+C to stop)" \
"One of the guide's project ideas. As LED 1 (red) gets brighter, LED 2 (blue) gets dimmer, because one uses level and the other 255 - level." \
"$(show_and_run 07_crossfade.py)"

  cmd "Extra: a slider theremin (needs a buzzer, Ctrl+C to stop)" \
"The Pico H has no speaker, so this needs one part the calendar doesn't include: a PASSIVE piezo buzzer (an active one only beeps at one pitch). Unplug USB, then wire GP15 (pin 20) to one buzzer leg and GND (pin 18) to the other. PWM switches the pin on and off, like Day 2's fade, but here the frequency is the note you hear: the slider picks it, from 200 Hz to 2000 Hz. No buzzer? Press [s] to skip." \
"$(show_and_run 08_theremin.py)"

  cmd "Turn everything off" \
"Addressable LEDs keep their last colour. This sends (0, 0, 0) to both." \
"$MPR exec \"from machine import Pin; from neopixel import NeoPixel; L=[NeoPixel(Pin(p), 1) for p in (2, 5)]; [(x.fill((0, 0, 0)), x.write()) for x in L]; print('All off')\""

  explain "If the slider doesn't behave" \
"1) Always about 65000: the GND leg (pin 28) isn't connected.  2) Stuck mid-range or random: the wiper isn't on GP28 (pin 34).  3) Readings jump about, or the response isn't smooth from end to end: try swapping the 3.3 V and GND wires on the two outer legs. Some readers found the diagram's top legs the other way round.  4) It gets warm: unplug at once and check the slider isn't on the 5 V rail."

  explain "If an LED goes dark" \
"Fitting the slider means working around the Day 6 LEDs, and they're easy to knock out or put back the wrong way.  1) One LED dark, the other fine: it's probably in back to front (legs 4-3-2-1). The longest leg (2) must be second from the left.  2) Both dark: check VBUS (pin 40) is still on the red rail. It sits right next to pin 36, the slider's 3V3 wire.  The next step checks the data pins."

  cmd "Check the LED data pins" \
"If an LED stays dark, this checks its data pin. The Pico pulls each pin up, then down. A healthy pin reads 1 then 0. A pin that reads 0 both times is tied to ground: usually that LED is in back to front, or its data wire shares a row with GND (pin 3 sits right next to GP2). Unplug USB, fix the wiring, then run this again." \
"$MPR exec \"from machine import Pin; [print('GP%d' % n, 'pull-up ->', Pin(n, Pin.IN, Pin.PULL_UP).value(), ' pull-down ->', Pin(n, Pin.IN, Pin.PULL_DOWN).value()) for n in (2, 5)]\""

  # ── Part 4: save your work ─────────────────────────────────────────
  cmd "Commit today's work" \
"Save Day 7 in git. Check git status first so you know exactly what's going in." \
"git status --short && git add README.md let-it-glow/README.md let-it-glow/day07 && git commit -m 'Day 7: time to slide'"

  explain "Day 7 recap" \
"You met analogue inputs: a potentiometer as a voltage divider, the Pico's three ADC pins, and read_u16()'s 0 to 65535. In code you split a range with if/elif, scaled a reading to 0-255 with round(), and used one as a time delay. The extras added smoothing, dead zones, a colour dial and a cross-fade. LEAVE THE CIRCUIT AS IT IS: the guide says Day 8 is another blinky day."
}

dn_main "$@"
