# Extra – a smooth rainbow on both LEDs, written in ordinary R, G, B (Ctrl+C to stop)
# Why the guide's red is (0, 255, 0): MicroPython's neopixel module assumes the
# common LED type that wants GREEN first, so by default it swaps your first two
# numbers before sending them. These LEDs want RED first, so that swap is the
# wrong way round for them. ORDER (0, 1, 2, 3) tells the module to send the
# numbers as given, and then (255, 0, 0) really is red.
# If red and green still come out swapped, delete the two ORDER lines.
from machine import Pin
from neopixel import NeoPixel
import time

led1 = NeoPixel(Pin(2), 1)
led2 = NeoPixel(Pin(5), 1)
led1.ORDER = (0, 1, 2, 3)     # R, G, B in, R, G, B out: no swap
led2.ORDER = (0, 1, 2, 3)
BRIGHTNESS = 0.3              # 0 to 1: full brightness is a lot at 10 mm

def wheel(pos):
    # 0-255 around the colour wheel: red -> green -> blue -> back to red
    pos = pos % 256
    if pos < 85:
        r, g, b = 255 - pos * 3, pos * 3, 0
    elif pos < 170:
        pos -= 85
        r, g, b = 0, 255 - pos * 3, pos * 3
    else:
        pos -= 170
        r, g, b = pos * 3, 0, 255 - pos * 3
    return (int(r * BRIGHTNESS), int(g * BRIGHTNESS), int(b * BRIGHTNESS))

def show(led, colour):
    led.fill(colour)
    led.write()

try:
    print("Red first? Then the order is right.")
    show(led1, (255, 0, 0)); show(led2, (255, 0, 0))
    time.sleep(2)
    step = 0
    while True:
        show(led1, wheel(step))
        show(led2, wheel(step + 128))     # LED 2 runs half a wheel behind
        step = (step + 1) % 256
        time.sleep_ms(20)
except KeyboardInterrupt:
    show(led1, (0, 0, 0)); show(led2, (0, 0, 0))
    print("Stopped, both off")
