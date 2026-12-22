# Guide 3 – temperature indication ring (Ctrl+C to stop)
# A dictionary turns a whole-degree temperature into an LED number. 20°C is
# LED 6, top middle. Change the range to suit your room: centre it on what
# 04_readable.py says. Warm the sensor gently with a finger to move it.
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

LEDdict = {
    14: 0, 15: 1, 16: 2, 17: 3, 18: 4, 19: 5,
    20: 6, 21: 7, 22: 8, 23: 9, 24: 10, 25: 11,
}

try:
    while True:
        temperature = round(dht20.measure()["t"])
        if temperature not in LEDdict:
            print(temperature, "*** Out of temperature range ***")
        else:
            LEDindex = LEDdict[temperature]
            print("Temperature:", temperature, "LED index:", LEDindex)
            ring.fill((0, 0, 0))
            ring[LEDindex] = (10, 0, 0)
            ring.write()
        time.sleep(2)
except KeyboardInterrupt:
    ring.fill((0, 0, 0))
    ring.write()
    print("Stopped, ring off")
