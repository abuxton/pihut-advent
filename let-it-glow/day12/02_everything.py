# Guide 2 – the everything script: a tour of what the LCD library can do (about 40 s)
# Watch the screen: each step says what it's doing, then waits 3 seconds.
# move_to(column, row) counts from 0: columns 0-15, rows 0-1.
# Wiring: LCD GND -> pin 38, VCC -> VBUS (pin 40), SDA -> GP14 (pin 19), SCL -> GP15 (pin 20).
from machine import Pin, I2C
from pico_i2c_lcd import I2cLcd
import time

i2c = I2C(1, sda=Pin(14), scl=Pin(15), freq=400000)
lcd = I2cLcd(i2c, 0x27, 2, 16)

def clear_lcd():
    # Leave whatever's on screen up for 3 seconds, then wipe it
    time.sleep(3)
    lcd.clear()

lcd.clear()
lcd.putstr("Top row")
lcd.move_to(0, 1)               # first column, second row
lcd.putstr("Bottom row")
clear_lcd()

# putstr only takes text, so numbers go through str() first
name = "Pico"
count = 12
temperature = 21.5
lcd.putstr("Day " + str(count) + ", " + name)
lcd.move_to(0, 1)
lcd.putstr(str(temperature) + " degrees")
clear_lcd()

lcd.putstr("Backlight off...")
time.sleep(1)
lcd.backlight_off()
time.sleep(2)
lcd.backlight_on()
lcd.move_to(0, 1)
lcd.putstr("...and on again")
clear_lcd()

lcd.putstr("Cursor on:")
lcd.show_cursor()               # an underline where the next letter goes
clear_lcd()
lcd.hide_cursor()

lcd.putstr("Blinking cursor:")
lcd.blink_cursor_on()           # a flashing block instead
clear_lcd()
lcd.blink_cursor_off()

lcd.putstr("Long text wraps onto the next row")   # 33 letters: watch where it goes
clear_lcd()

lcd.putstr("That's the lot!")
print("Tour finished")
