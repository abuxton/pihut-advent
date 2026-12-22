# Activity 2 – name your colours with variables
from machine import Pin
from neopixel import NeoPixel
import time

GRBled = NeoPixel(Pin(2), 1)

# These LEDs take their colours in G, R, B order, so the first two numbers are
# swapped from the usual R, G, B: red is (0, 255, 0) here. The mixed colours are
# the guide's tested values, because equal-looking numbers don't always mix as expected.
white = (240, 140, 255)
red = (0, 255, 0)
green = (255, 0, 0)
blue = (0, 0, 255)
yellow = (255, 175, 150)
orange = (238, 223, 105)
pink = (150, 150, 200)
purple = (40, 100, 255)
iceblue = (150, 25, 200)
unicorn = (175, 150, 255)
bogey = (215, 100, 0)

GRBled.fill(green)            # change green to any name above
GRBled.write()
print("Showing green. Edit the fill() line to try another colour.")
