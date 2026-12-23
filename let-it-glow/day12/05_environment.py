# Guide 5 – the room's temperature and humidity on the LCD (BOOTSEL or Ctrl+C to stop)
# The labels are written once; only the numbers are rewritten, every 5 seconds.
# The guide warns that 10.1 going to 9.9 leaves a stray digit behind. "{:5.1f}"
# always makes the number 5 characters wide, spaces in front, so the old one is
# always covered.
# Needs dht20.py (Day 9's library), lcd_api.py and pico_i2c_lcd.py on the Pico.
# The newer dht20 library: DHT20(i2c) and measure(), not the guide's DHT20(0x38, i2c) and .measurements.
# Wiring: LCD GND -> pin 38, VCC -> VBUS (pin 40), SDA -> GP14 (pin 19), SCL -> GP15 (pin 20).
# Sensor, waffle side facing you, 1 -> 3V3 (pin 36), 2 -> GP14, 3 -> GND (pin 18), 4 -> GP15.
from machine import Pin, I2C
from pico_i2c_lcd import I2cLcd
from dht20 import DHT20
import rp2
import time

def pause(ms):
    # Wait ms milliseconds, checking the Pico's BOOTSEL button every 10 ms.
    for _ in range(max(ms // 10, 1)):
        if rp2.bootsel_button():
            raise KeyboardInterrupt
        time.sleep_ms(min(ms, 10))

i2c = I2C(1, sda=Pin(14), scl=Pin(15), freq=400000)   # one bus, two devices
lcd = I2cLcd(i2c, 0x27, 2, 16)
dht20 = DHT20(i2c)

lcd.clear()
lcd.putstr("Temp:")
lcd.move_to(0, 1)
lcd.putstr("Humidity:")
try:
    while True:
        measurements = dht20.measure()
        lcd.move_to(11, 0)
        lcd.putstr("{:5.1f}".format(measurements["t"]))    # columns 11 to 15
        lcd.move_to(11, 1)
        lcd.putstr("{:5.1f}".format(measurements["rh"]))
        pause(5000)
except KeyboardInterrupt:
    lcd.clear()
    print("Stopped")
