# Activity 2 – light several LEDs, one line each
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

blue = (0, 0, 10)
ring[0] = blue                # set as many as you like...
ring[3] = blue
ring[6] = blue
ring[9] = blue
ring.write()                  # ...then one write() shows them all at once
print("LEDs 0, 3, 6 and 9 are blue: the quarter hours of a clock.")
