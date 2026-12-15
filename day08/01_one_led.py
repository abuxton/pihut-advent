# Activity 1 – light one LED on the ring
# Wiring: ring facing forwards, top-right of the breadboard. Ring pins (labelled on the back):
#   1 DIN -> GP2 (pin 4), 2 5V -> red rail (VBUS, pin 40), 3 GND -> blue rail (GND, pin 3),
#   4 DOUT not connected. The Day 6 LEDs are out; the Day 7 slider stays.
# This ring takes ordinary R, G, B: (10, 0, 0) is red. It is BRIGHT: keep numbers low.
from machine import Pin
from neopixel import NeoPixel
import time

ring = NeoPixel(Pin(2), 12)   # data on GP2, 12 LEDs on that pin

ring.fill((0, 0, 0))          # start from dark
ring.write()
time.sleep(1)

ring[0] = (10, 0, 0)          # LEDs are numbered 0 to 11: this is the first one
ring.write()
print("LED 0 is red. Try another number from 0 to 11 in ring[0].")
