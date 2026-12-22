# Extra – lowest, highest and now, on one ring (Ctrl+C to stop)
# Blue LED = coldest so far, amber = warmest so far, red = now. Same
# 14-25°C scale as Guide 3, worked out with sums instead of a dictionary.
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
LOWEST = 14                   # LED 0's temperature; LED 11 is LOWEST + 11

def led_for(t):
    return min(max(round(t) - LOWEST, 0), 11)   # clamp to 0-11

coldest = warmest = dht20.measure()["t"]
try:
    while True:
        t = dht20.measure()["t"]
        coldest = min(coldest, t)
        warmest = max(warmest, t)
        ring.fill((0, 0, 0))
        ring[led_for(coldest)] = (0, 0, 10)
        ring[led_for(warmest)] = (10, 4, 0)
        ring[led_for(t)] = (12, 0, 0)       # set last, so "now" wins a tie
        ring.write()
        print(f"now {t:.1f}  min {coldest:.1f}  max {warmest:.1f} °C")
        time.sleep(2)
except KeyboardInterrupt:
    ring.fill((0, 0, 0))
    ring.write()
    print("Stopped, ring off")
