# Activity 7 – a random LED, a random colour, over and over (Ctrl+C to stop)
# WARNING: fast flashing light.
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

try:
    while True:
        led = random.randint(0, 11)  # randint includes both ends: 0 to 11
        ring[led] = (random.randint(0, 50), random.randint(0, 50), random.randint(0, 50))
        ring.write()
        time.sleep(0.05)
        ring.fill((0, 0, 0))
        ring.write()
except KeyboardInterrupt:
    ring.fill((0, 0, 0))
    ring.write()
    print("Stopped, ring off")
