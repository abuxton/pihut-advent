# Guide 8 – random colour finder (BOOTSEL or Ctrl+C to stop)
# Every 5 seconds: three random numbers from 0 to 255 make a colour, the strand
# shows it and the LCD shows its R, G and B values. Spot one you like? Write it down.
# The strand gets each value divided by 5 (so 50 at most, as on Day 10): same colour, less glare.
# Wiring: LCD GND -> pin 38, VCC -> VBUS (pin 40), SDA -> GP14 (pin 19), SCL -> GP15 (pin 20).
# Strand stays from Day 10: striped 5V -> VBUS (pin 40), DIN -> GP2 (pin 4), GND -> pin 3.
from machine import Pin, I2C
from neopixel import NeoPixel
from pico_i2c_lcd import I2cLcd
import random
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

lcd.clear()
lcd.putstr("This colour is:")
try:
    while True:
        r = random.randint(0, 255)
        g = random.randint(0, 255)
        b = random.randint(0, 255)
        strand.fill((r // 5, g // 5, b // 5))
        strand.write()
        lcd.move_to(0, 1)
        lcd.putstr("R{:<3} G{:<3} B{:<3}".format(r, g, b))   # "R12  G200 B7  ": fixed width again
        print(r, g, b)
        pause(5000)
except KeyboardInterrupt:
    strand.fill((0, 0, 0))
    strand.write()
    lcd.clear()
    print("Stopped, strand off")
