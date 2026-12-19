# Guide 4 – static odds and evens: red and green, like old fairy lights
# % is modulo, the remainder after dividing. led % 2 is 0 for even numbers.
# Wiring: everything from Day 9 is out. Strand wires, left to right:
#   striped (5V) -> VBUS (pin 40), middle (DIN) -> GP2 (pin 4), right (GND) -> GND (pin 3).
# Colours wrong? Run 00_colour_order.py to find your strand's ORDER.
from machine import Pin
from neopixel import NeoPixel

GPIOnumber = 2
LEDcount = 15
red = (50, 0, 0)              # the guide uses 255; 50 is kinder to your eyes
green = (0, 50, 0)

strand = NeoPixel(Pin(GPIOnumber), LEDcount)
strand.ORDER = (2, 1, 0, 3)  # my strand is BGR; delete this line if yours shows red without it

print("12 % 5 =", 12 % 5)
for led in range(LEDcount):
    if led % 2 == 0:          # even
        strand[led] = red
    else:                     # odd
        strand[led] = green
strand.write()
print("Evens red, odds green")
