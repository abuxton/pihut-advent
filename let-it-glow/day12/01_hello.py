# Guide 1 – test the LCD: "Hello, World!" on the top row
# Nothing showing, or a row of white blocks? Turn the blue contrast screw on the
# back a little at a time (usually clockwise). It's delicate: don't force it at the ends.
# No backlight at all? The black jumper on the backpack's 2-pin header must be on.
# Needs lcd_api.py and pico_i2c_lcd.py on the Pico (the lesson copies them).
# Wiring: LCD GND -> pin 38, VCC -> VBUS (pin 40), SDA -> GP14 (pin 19), SCL -> GP15 (pin 20).
from machine import Pin, I2C
from pico_i2c_lcd import I2cLcd

LCD_ADDR = 0x27   # from the I2C scan; some backpacks are 0x3F
i2c = I2C(1, sda=Pin(14), scl=Pin(15), freq=400000)
lcd = I2cLcd(i2c, LCD_ADDR, 2, 16)   # address, rows, columns

lcd.putstr("Hello, World!")
print("Done: is it on the screen?")
