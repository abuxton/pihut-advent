# Activity 5 – a light that runs round and back again (Ctrl+C to stop)
# WARNING: fast moving light.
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

def light(led):
    ring[led] = (5, 0, 5)     # a dim purple
    ring.write()
    time.sleep(0.09)
    ring.fill((0, 0, 0))
    ring.write()

try:
    while True:
        for led in range(12):            # 0, 1, 2 ... 11
            light(led)
        for led in reversed(range(12)):  # 11, 10, 9 ... 0
            light(led)
except KeyboardInterrupt:
    ring.fill((0, 0, 0))
    ring.write()
    print("Stopped, ring off")
