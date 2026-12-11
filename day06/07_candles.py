# Extra – two flickering candles (Ctrl+C to stop)
# A warm orange that wobbles at random, a little differently on each LED.
from machine import Pin
from neopixel import NeoPixel
import time
import random

candles = [NeoPixel(Pin(2), 1), NeoPixel(Pin(5), 1)]

def flame():
    # GRB order: (green, red, blue). Lots of red, some green, no blue = orange.
    heat = random.randint(90, 255)               # how bright this flicker is
    return (heat * 35 // 100, heat, 0)

try:
    while True:
        for candle in candles:
            candle.fill(flame())
            candle.write()
        time.sleep_ms(random.randint(40, 120))   # uneven timing looks more real
except KeyboardInterrupt:
    for candle in candles:
        candle.fill((0, 0, 0))
        candle.write()
    print("Candles out")
