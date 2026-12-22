# Check the wiring – ask the I2C bus who's there
# Every I2C device answers to an address. The DHT20's is 0x38 (56 in decimal).
# Wiring: sensor on the right of the breadboard, grille (waffle side) facing you, legs 1-4 left to right:
#   1 VDD -> 3V3 OUT (pin 36, NOT the red rail: that is 5 V), 2 SDA -> GP14 (pin 19),
#   3 GND -> GND (pin 18), 4 SCL -> GP15 (pin 20). The Day 7 slider is out.
# Needs dht20.py on the Pico (the lesson downloads and copies it).
from machine import Pin, I2C

i2c = I2C(1, sda=Pin(14), scl=Pin(15))   # I2C1 on GP14 (SDA) and GP15 (SCL)
found = i2c.scan()
print("Found:", [hex(address) for address in found])
if 0x38 in found:
    print("DHT20 found at 0x38. Wiring looks good.")
else:
    print("No DHT20. Unplug USB and check the four sensor wires.")
