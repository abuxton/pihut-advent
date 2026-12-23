# Extra – who's on the I2C bus? Run this before anything else today.
# The LCD's backpack and the temperature sensor share GP14 (SDA) and GP15 (SCL).
# Each answers to its own address, so expect two: 0x27 (LCD) and 0x38 (sensor).
# Some backpacks are 0x3F instead of 0x27: if yours is, change LCD_ADDR in every script.
# Wiring: LCD GND -> pin 38, VCC -> VBUS (pin 40), SDA -> GP14 (pin 19), SCL -> GP15 (pin 20).
# Sensor, waffle side facing you, 1 -> 3V3 (pin 36), 2 -> GP14, 3 -> GND (pin 18), 4 -> GP15.
from machine import Pin, I2C

NAMES = {0x27: "LCD backpack", 0x3F: "LCD backpack (the other common address)",
         0x38: "temperature sensor"}

i2c = I2C(1, sda=Pin(14), scl=Pin(15), freq=400000)
found = i2c.scan()
if not found:
    print("Nothing found: check SDA is on pin 19 and SCL on pin 20")
for address in found:
    print(hex(address), "-", NAMES.get(address, "something else"))
if 0x38 in found and not (0x27 in found or 0x3F in found):
    print("No LCD: check its four wires, and that VCC is on VBUS (pin 40)")
if found and 0x38 not in found:
    print("No sensor: check it's the right way round, waffle side facing you")
