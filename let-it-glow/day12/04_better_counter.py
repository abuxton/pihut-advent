# Guide 4 – a better counter: no flicker (BOOTSEL or Ctrl+C to stop)
# "Count: " is 7 characters, written once. Each loop only moves to column 7
# and writes the number over the old one. Nothing is cleared, so nothing flickers.
# Wiring: LCD GND -> pin 38, VCC -> VBUS (pin 40), SDA -> GP14 (pin 19), SCL -> GP15 (pin 20).
from machine import Pin, I2C
from pico_i2c_lcd import I2cLcd
import rp2
import time

def pause(ms):
    # Wait ms milliseconds, checking the Pico's BOOTSEL button every 10 ms.
    for _ in range(max(ms // 10, 1)):
        if rp2.bootsel_button():
            raise KeyboardInterrupt
        time.sleep_ms(min(ms, 10))

i2c = I2C(1, sda=Pin(14), scl=Pin(15), freq=400000)
lcd = I2cLcd(i2c, 0x27, 2, 16)

lcd.clear()
lcd.putstr("Count: ")
try:
    for i in range(500):
        lcd.move_to(7, 0)       # column 7, top row: just after "Count: "
        lcd.putstr(str(i))      # counting up, each number is as long as the last or longer
        pause(1000)
except KeyboardInterrupt:
    lcd.clear()
    print("Stopped")
