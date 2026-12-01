# Explore – the RP2040's built-in temperature sensor (ADC channel 4)
# Rough reading of the chip itself, not the room – Day 9 brings a proper sensor.
from machine import ADC
import time

sensor = ADC(4)
CONVERSION = 3.3 / 65535

while True:
    voltage = sensor.read_u16() * CONVERSION
    temp_c = 27 - (voltage - 0.706) / 0.001721
    print("Chip temperature: {:.1f} °C".format(temp_c))
    time.sleep(1)
