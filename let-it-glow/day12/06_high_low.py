# Guide 6 – current, lowest and highest temperature (BOOTSEL or Ctrl+C to stop)
# The first reading is both the low and the high. After that, each reading is
# checked: lower than the low? New low. Higher than the high? New high.
# Breathe on the sensor (gently) to push the high up.
# Needs dht20.py, lcd_api.py and pico_i2c_lcd.py on the Pico.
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

def show(column, row, value):
    # A temperature, 5 characters wide, so a shorter number covers a longer one
    lcd.move_to(column, row)
    lcd.putstr("{:5.1f}".format(value))

i2c = I2C(1, sda=Pin(14), scl=Pin(15), freq=400000)
lcd = I2cLcd(i2c, 0x27, 2, 16)
dht20 = DHT20(i2c)

lcd.clear()
lcd.putstr("Current:")
lcd.move_to(0, 1)
lcd.putstr("L:       H:")      # L at column 0, H at column 9

lowtemp = hightemp = round(dht20.measure()["t"], 1)
show(2, 1, lowtemp)
show(11, 1, hightemp)
try:
    while True:
        tempnow = round(dht20.measure()["t"], 1)
        show(11, 0, tempnow)
        if tempnow < lowtemp:
            lowtemp = tempnow
            show(2, 1, lowtemp)
        if tempnow > hightemp:
            hightemp = tempnow
            show(11, 1, hightemp)
        pause(5000)
except KeyboardInterrupt:
    lcd.clear()
    print("Stopped. Low", lowtemp, "high", hightemp)
