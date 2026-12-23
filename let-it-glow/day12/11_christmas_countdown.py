# Extra – the Christmas countdown (BOOTSEL or Ctrl+C to stop)
# The Pico has a clock but doesn't know the date: it starts at 2021 every time it powers up.
# The lesson runs "mpremote rtc --set" first, which copies your computer's time onto it.
# time.mktime() turns a date into seconds, so seconds to go = Christmas - now.
# divmod() splits that into days, hours, minutes and seconds. The bottom row is
# rewritten every second at a fixed width, like activity 4: no clear, no flicker.
# The strand runs a candy cane; on Christmas Day it goes rainbow.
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

def wheel(pos):
    # 0-255 round the colour wheel: red -> green -> blue -> red, at brightness 40
    pos %= 256
    if pos < 85:
        return (40 - pos * 40 // 85, pos * 40 // 85, 0)
    if pos < 170:
        pos -= 85
        return (0, 40 - pos * 40 // 85, pos * 40 // 85)
    pos -= 170
    return (pos * 40 // 85, 0, 40 - pos * 40 // 85)

def next_christmas(now):
    # Midnight at the start of 25 December: this year's, or next year's once Boxing Day comes
    year = now[0] + (1 if (now[1], now[2]) > (12, 25) else 0)
    return time.mktime((year, 12, 25, 0, 0, 0, 0, 0))

lcd.clear()
if time.localtime()[0] < 2025:
    lcd.putstr("Clock not set:")
    lcd.move_to(0, 1)
    lcd.putstr("mpremote rtc")
    print("The Pico doesn't know the date. Run: mpremote rtc --set")
    raise SystemExit

frame = 0
shown = None
try:
    while True:
        now = time.localtime()
        if now[1] == 12 and now[2] == 25:
            top, bottom = "Merry Christmas!", "  It's here! :)"
            for led in range(15):
                strand[led] = wheel(led * 256 // 15 + frame * 8)
        else:
            left = next_christmas(now) - time.mktime(now)
            days, left = divmod(left, 86400)
            hours, left = divmod(left, 3600)
            minutes, seconds = divmod(left, 60)
            top = "Christmas in:"
            bottom = "{:>3}d {:02}h {:02}m {:02}s".format(days, hours, minutes, seconds)
            for led in range(15):
                strand[led] = (40, 0, 0) if (led + frame) % 4 < 2 else (20, 20, 20)
        if top != shown:                       # the top row only changes on the day itself
            lcd.clear()
            lcd.putstr(top)
            shown = top
        lcd.move_to(0, 1)
        lcd.putstr("{:<16}".format(bottom))    # always 16 wide: covers whatever was there
        strand.write()
        frame += 1
        pause(1000)
except KeyboardInterrupt:
    strand.fill((0, 0, 0))
    strand.write()
    lcd.clear()
    print("Stopped, strand off")
