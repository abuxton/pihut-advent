# Activity 5 – pass the light from one LED to the other (Ctrl+C to stop)
# LED 2 is wired like LED 1 (5V and GND to the same rails) but its DIN goes to
# GP5 (pin 7). Each LED has its own data pin: they're not daisy-chained.
from machine import Pin
from neopixel import NeoPixel
import time

GRBled1 = NeoPixel(Pin(2), 1)
GRBled2 = NeoPixel(Pin(5), 1)

def off(led):
    led.fill((0, 0, 0))
    led.write()

try:
    while True:
        for i in range(255):              # LED 1 fades up...
            GRBled1.fill((i, 0, 0))
            GRBled1.write()
            time.sleep(0.005)
        off(GRBled1)                      # ...snaps off...
        for i in reversed(range(255)):    # ...and LED 2 fades out from full
            GRBled2.fill((i, 0, 0))
            GRBled2.write()
            time.sleep(0.005)
except KeyboardInterrupt:
    off(GRBled1)
    off(GRBled2)
    print("Stopped, both off")
