# Activity 6 – the spinning wheel of colour: a new random colour each lap (Ctrl+C to stop)
# WARNING: fast moving, changing light.
# Wiring: ring facing forwards, top-right of the breadboard. Ring pins (labelled on the back):
#   1 DIN -> GP2 (pin 4), 2 5V -> red rail (VBUS, pin 40), 3 GND -> blue rail (GND, pin 3),
#   4 DOUT not connected. The Day 6 LEDs are out; the Day 7 slider stays.
# This ring takes ordinary R, G, B: (10, 0, 0) is red. It is BRIGHT: keep numbers low.
from machine import Pin
from neopixel import NeoPixel
import random
import time

ring = NeoPixel(Pin(2), 12)
ring.fill((0, 0, 0))
ring.write()
time.sleep(1)

FILL = False                  # True: leave each LED lit, so the ring fills with colour

try:
    while True:
        r = random.randint(0, 100)   # up to 255 if you want it brighter
        g = random.randint(0, 100)
        b = random.randint(0, 100)
        for led in range(12):
            ring[led] = (r, g, b)
            ring.write()
            time.sleep(0.05)
            if not FILL:
                ring.fill((0, 0, 0))
                ring.write()
except KeyboardInterrupt:
    ring.fill((0, 0, 0))
    ring.write()
    print("Stopped, ring off")
