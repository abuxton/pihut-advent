# Guide 2 – readable readings (Ctrl+C to stop)
# round() trims to 1 decimal place; an f-string puts values inside text.
# Wiring: sensor on the right of the breadboard, grille (waffle side) facing you, legs 1-4 left to right:
#   1 VDD -> 3V3 OUT (pin 36, NOT the red rail: that is 5 V), 2 SDA -> GP14 (pin 19),
#   3 GND -> GND (pin 18), 4 SCL -> GP15 (pin 20). The Day 7 slider is out.
# Needs dht20.py on the Pico (the lesson downloads and copies it).
from machine import Pin, I2C
from dht20 import DHT20
import time

i2c1 = I2C(1, sda=Pin(14), scl=Pin(15))
dht20 = DHT20(i2c1)

while True:
    measurements = dht20.measure()
    print("-- Environment ---------")
    print(f"Temperature: {round(measurements['t'], 1)}°C")
    print(f"Humidity:    {round(measurements['rh'], 1)}%")
    print("------------------------")
    print()
    time.sleep(5)
