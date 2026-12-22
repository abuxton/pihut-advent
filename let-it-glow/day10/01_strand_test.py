# Guide 1 – simple strand test: all 15 red for 10 seconds
# Wiring: everything from Day 9 is out. Strand wires, left to right:
#   striped (5V) -> VBUS (pin 40), middle (DIN) -> GP2 (pin 4), right (GND) -> GND (pin 3).
# Colours wrong? Run 00_colour_order.py to find your strand's ORDER.
from machine import Pin
from neopixel import NeoPixel
import time

strand = NeoPixel(Pin(2), 15)
strand.ORDER = (2, 1, 0, 3)  # my strand is BGR; delete this line if yours shows red without it

strand.fill((50, 0, 0))
strand.write()
print("All 15 should be red. Not red? Run 00_colour_order.py.")
time.sleep(10)
strand.fill((0, 0, 0))
strand.write()
print("Off")
