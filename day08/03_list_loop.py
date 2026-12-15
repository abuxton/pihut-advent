# Activity 2b – the same four LEDs, from a list with a for loop
# Wiring: ring facing forwards, top-right of the breadboard. Ring pins (labelled on the back):
#   1 DIN -> GP2 (pin 4), 2 5V -> red rail (VBUS, pin 40), 3 GND -> blue rail (GND, pin 3),
#   4 DOUT not connected. The Day 6 LEDs are out; the Day 7 slider stays.
# This ring takes ordinary R, G, B: (10, 0, 0) is red. It is BRIGHT: keep numbers low.
from machine import Pin
from neopixel import NeoPixel
import time

ring = NeoPixel(Pin(2), 12)

ring.fill((0, 0, 0))
ring.write()
time.sleep(1)

myleds = [0, 3, 6, 9]         # add or remove numbers here, not lines of code
for led in myleds:
    ring[led] = (0, 0, 10)
    ring.write()
print("Same result, less typing. Try myleds = [1, 2, 3, 4].")
