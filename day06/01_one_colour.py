# Activity 1 – light one addressable LED a single colour
# Wiring (LED 1, legs left to right): leg 1 5V -> red rail <- VBUS (pin 40)
#   leg 2 DOUT (longest) unused, leg 3 GND -> blue rail <- GND (pin 3),
#   leg 4 DIN -> GP2 (pin 4)
from machine import Pin
from neopixel import NeoPixel
import time

GRBled = NeoPixel(Pin(2), 1)  # data on GP2, and there's 1 LED on that pin

GRBled.fill((0, 0, 255))      # three numbers, 0-255 each, one per colour channel
GRBled.write()                # nothing changes until you write() it to the LED
print("LED lit. Try 10 instead of 255 to dim it, or (150, 0, 0).")
