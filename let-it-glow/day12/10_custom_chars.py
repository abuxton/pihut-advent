# Extra – draw your own characters: trees, snow and presents (BOOTSEL or Ctrl+C to stop)
# Each character on the LCD is a grid 5 dots wide and 8 tall. custom_char(slot, rows)
# stores your own in one of 8 slots, 0 to 7, as 8 numbers, one per row: in 0b00100,
# each 1 is a lit dot. Then chr(slot) prints it like any other letter.
# The top row stays put; snow and the odd present fall at random on the bottom row,
# while the strand twinkles warm white.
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

TREE = [0b00100,
        0b01110,
        0b00100,
        0b01110,
        0b11111,
        0b01110,
        0b11111,
        0b00100]
SNOW = [0b00000,
        0b10101,
        0b01110,
        0b11011,
        0b01110,
        0b10101,
        0b00000,
        0b00000]
PRESENT = [0b01010,
           0b00100,
           0b11111,
           0b10101,
           0b11111,
           0b10101,
           0b11111,
           0b00000]
lcd.custom_char(0, TREE)
lcd.custom_char(1, SNOW)
lcd.custom_char(2, PRESENT)
tree, snow, present = chr(0), chr(1), chr(2)

lcd.clear()
lcd.putstr(tree + " Let it Glow! " + tree)   # 1 + 14 + 1 = 16 characters
levels = [0] * 15
try:
    while True:
        bottom = ""
        for _ in range(16):
            pick = random.randint(0, 9)
            bottom += snow if pick < 3 else present if pick == 9 else " "
        lcd.move_to(0, 1)
        lcd.putstr(bottom)
        for _ in range(6):                  # twinkle for 0.6 s, then new snow
            for led in range(15):
                levels[led] = max(levels[led] - 4, 0)
            levels[random.randint(0, 14)] = 40
            for led in range(15):
                b = levels[led]
                strand[led] = (b, b * 3 // 4, b // 3)
            strand.write()
            pause(100)
except KeyboardInterrupt:
    strand.fill((0, 0, 0))
    strand.write()
    lcd.clear()
    print("Stopped, strand off")
