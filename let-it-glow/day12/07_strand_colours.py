# Guide 7 – the strand's colour, named on the LCD (BOOTSEL or Ctrl+C to stop)
# A dictionary maps names to colours. The guide points out that a dictionary
# doesn't promise to keep its order, so this loops over a list of the names instead:
# the list decides the order, the dictionary looks the colour up.
# Wiring: LCD GND -> pin 38, VCC -> VBUS (pin 40), SDA -> GP14 (pin 19), SCL -> GP15 (pin 20).
# Strand stays from Day 10: striped 5V -> VBUS (pin 40), DIN -> GP2 (pin 4), GND -> pin 3.
from machine import Pin, I2C
from neopixel import NeoPixel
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
strand = NeoPixel(Pin(2), 15)
strand.ORDER = (2, 1, 0, 3)  # my strand is BGR; delete this line if yours shows red without it

mycolours = {
    "Red": (50, 0, 0),
    "Green": (0, 50, 0),
    "Blue": (0, 0, 50),
    "White": (30, 30, 30),
}
order = ["Red", "Green", "Blue", "White"]

strand.fill((0, 0, 0))
strand.write()
try:
    while True:
        for name in order:
            lcd.clear()
            strand.fill(mycolours[name])
            strand.write()
            lcd.putstr("Strand colour:")
            lcd.move_to(0, 1)
            lcd.putstr(name)
            pause(2000)
except KeyboardInterrupt:
    strand.fill((0, 0, 0))
    strand.write()
    lcd.clear()
    print("Stopped, strand off")
