# Activity 4 – fade up in one colour, down in another (Ctrl+C to stop)
from machine import Pin
from neopixel import NeoPixel
import time

GRBled = NeoPixel(Pin(2), 1)

try:
    while True:
        for i in range(255):              # 0 up to 254: brighter and brighter
            GRBled.fill((i, 0, 0))        # first number is green on these LEDs
            GRBled.write()
            time.sleep(0.005)
        for i in reversed(range(255)):    # 254 down to 0: dimmer
            GRBled.fill((0, i, 0))        # second number is red
            GRBled.write()
            time.sleep(0.005)
except KeyboardInterrupt:
    GRBled.fill((0, 0, 0))
    GRBled.write()
    print("Stopped, LED off")
