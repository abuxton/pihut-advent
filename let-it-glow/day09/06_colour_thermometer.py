# Extra – the whole ring is a thermometer colour (Ctrl+C to stop)
# Blue when cold, red when warm, blended in between. Uses the exact reading,
# not a rounded one, so the colour shifts smoothly.
# Wiring: sensor on the right of the breadboard, grille (waffle side) facing you, legs 1-4 left to right:
#   1 VDD -> 3V3 OUT (pin 36, NOT the red rail: that is 5 V), 2 SDA -> GP14 (pin 19),
#   3 GND -> GND (pin 18), 4 SCL -> GP15 (pin 20). The Day 7 slider is out.
# Needs dht20.py on the Pico (the lesson downloads and copies it).
# Ring as Day 8: 1 DIN -> GP2 (pin 4), 2 5V -> red rail (VBUS), 3 GND -> blue rail.
from machine import Pin, I2C
from neopixel import NeoPixel
from dht20 import DHT20
import time

i2c1 = I2C(1, sda=Pin(14), scl=Pin(15))
dht20 = DHT20(i2c1)
ring = NeoPixel(Pin(2), 12)
COLD = 15.0                   # at or below: all blue
WARM = 25.0                   # at or above: all red
BRIGHT = 12                   # keep it gentle

try:
    while True:
        t = dht20.measure()["t"]
        share = min(max((t - COLD) / (WARM - COLD), 0), 1)   # 0 to 1
        colour = (round(BRIGHT * share), 0, round(BRIGHT * (1 - share)))
        ring.fill(colour)
        ring.write()
        print(f"{t:.1f}°C -> {colour}")
        time.sleep(2)
except KeyboardInterrupt:
    ring.fill((0, 0, 0))
    ring.write()
    print("Stopped, ring off")
