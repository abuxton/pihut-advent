# Guide 9 – scrolling text (BOOTSEL or Ctrl+C to stop)
# The screen is 16 characters wide, so show text[:16], the first 16. Then move
# the first character to the end, text[1:] + text[0], and show it again.
# Repeat and the message slides left. 16 spaces on the end leave a gap
# before it comes round again.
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

def scroll_left(text):
    text = text + 16 * " "
    while True:
        lcd.move_to(0, 0)
        lcd.putstr(text[:16])
        pause(500)
        text = text[1:] + text[0]

lcd.clear()
try:
    scroll_left("We have scrolling text!")
except KeyboardInterrupt:
    lcd.clear()
    print("Stopped")
