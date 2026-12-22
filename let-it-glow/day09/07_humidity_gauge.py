# Extra – humidity as a round bar graph, 0 to 100% over 12 LEDs (Ctrl+C to stop)
# Breathe on the sensor and watch it climb, then fall back.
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

try:
    while True:
        rh = dht20.measure()["rh"]
        lit = round(rh * 12 / 100)          # 0 to 12 LEDs
        for led in range(12):
            ring[led] = (0, 2, 10) if led < lit else (0, 0, 0)
        ring.write()
        print(f"Humidity {rh:.1f}% -> {lit} of 12")
        time.sleep(1)
except KeyboardInterrupt:
    ring.fill((0, 0, 0))
    ring.write()
    print("Stopped, ring off")
