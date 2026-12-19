# Guide 2 – Day 8's bounce, re-used with variables (FAST, BOOTSEL or Ctrl+C to stop)
# The pin, the LED count and the colour are set once, at the top. Change
# LEDcount to 12 and GPIOnumber to the ring's pin, and it runs on the ring.
# Wiring: everything from Day 9 is out. Strand wires, left to right:
#   striped (5V) -> VBUS (pin 40), middle (DIN) -> GP2 (pin 4), right (GND) -> GND (pin 3).
# Colours wrong? Run 00_colour_order.py to find your strand's ORDER.
from machine import Pin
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

GPIOnumber = 2
LEDcount = 15
mycolour = (50, 0, 0)

strand = NeoPixel(Pin(GPIOnumber), LEDcount)
strand.ORDER = (2, 1, 0, 3)  # my strand is BGR; delete this line if yours shows red without it

def light(i):
    strand.fill((0, 0, 0))
    strand[i] = mycolour
    strand.write()
    pause(90)

try:
    while True:
        for i in range(LEDcount):
            light(i)
        for i in reversed(range(LEDcount)):
            light(i)
except KeyboardInterrupt:
    strand.fill((0, 0, 0))
    strand.write()
    print("Stopped, strand off")
