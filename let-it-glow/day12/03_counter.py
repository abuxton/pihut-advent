# Guide 3 – a basic counter (BOOTSEL or Ctrl+C to stop)
# Clear the screen, write the count, wait a second, repeat. It works, but watch it
# flicker: clear() blanks everything before the new number goes on. Activity 4 fixes that.
# Wiring: LCD GND -> pin 38, VCC -> VBUS (pin 40), SDA -> GP14 (pin 19), SCL -> GP15 (pin 20).
from machine import Pin, I2C
from pico_i2c_lcd import I2cLcd
import rp2
import time

def pause(ms):
    # Wait ms milliseconds, checking the Pico's BOOTSEL button every 10 ms.
    # Pressing it stops the script just like Ctrl+C: the except below tidies up.
    for _ in range(max(ms // 10, 1)):
        if rp2.bootsel_button():
            raise KeyboardInterrupt
        time.sleep_ms(min(ms, 10))

i2c = I2C(1, sda=Pin(14), scl=Pin(15), freq=400000)
lcd = I2cLcd(i2c, 0x27, 2, 16)

try:
    for i in range(500):
        lcd.clear()
        lcd.putstr("Count: " + str(i))
        pause(1000)
except KeyboardInterrupt:
    lcd.clear()
    print("Stopped")
