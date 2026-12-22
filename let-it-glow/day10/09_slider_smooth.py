# Extra – Guide 6, fixed so it reaches 0 and 15 and doesn't twitch (BOOTSEL or Ctrl+C to stop)
# Day 7's tricks: average 8 readings, and dead zones at each end. The colour
# runs green to amber to red as you slide up, like Day 8's gauge.
# Wiring: everything from Day 9 is out. Strand wires, left to right:
#   striped (5V) -> VBUS (pin 40), middle (DIN) -> GP2 (pin 4), right (GND) -> GND (pin 3).
# Slider (as Day 7): front leg -> GND (pin 28), top-left -> 3V3 OUT (pin 36), top-right -> GP28 (pin 34).
# Colours wrong? Run 00_colour_order.py to find your strand's ORDER.
from machine import ADC, Pin
from neopixel import NeoPixel
import rp2
import time

def pause(ms):
    # Wait ms milliseconds, checking the Pico's BOOTSEL button every 10 ms.
    # Pressing it stops the script just like Ctrl+C: the except below tidies up.
    for _ in range(max(ms // 10, 1)):
        if rp2.bootsel_button():
            raise KeyboardInterrupt
        time.sleep_ms(min(ms, 10))

LEDcount = 15
LOW = 1000                    # use the ends you measured on Day 7
HIGH = 64500

strand = NeoPixel(Pin(2), LEDcount)
strand.ORDER = (2, 1, 0, 3)  # my strand is BGR; delete this line if yours shows red without it
potentiometer = ADC(Pin(28))

def level():
    total = 0
    for _ in range(8):
        total += potentiometer.read_u16()
    reading = total // 8
    if reading <= LOW:
        return 0
    if reading >= HIGH:
        return LEDcount
    return round((reading - LOW) * LEDcount / (HIGH - LOW))

def colour(led):
    if led < 8:
        return (0, 30, 0)     # green
    if led < 12:
        return (30, 15, 0)    # amber
    return (40, 0, 0)         # red

last = -1
try:
    while True:
        n = level()
        if n != last:
            for led in range(LEDcount):
                strand[led] = colour(led) if led < n else (0, 0, 0)
            strand.write()
            print(n, "of", LEDcount)
            last = n
        pause(30)
except KeyboardInterrupt:
    strand.fill((0, 0, 0))
    strand.write()
    print("Stopped, strand off")
