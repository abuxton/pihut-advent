# Find your strand's colour order: lights the first three LEDs, one per wire byte
# ORDER = (0, 1, 2, 3) sends the three numbers in the order you give them, so:
#   LED 1 shows what the strand does with the 1st byte,
#   LED 2 the 2nd byte, LED 3 the 3rd byte.
# Note each LED's colour, then set ORDER in the other scripts to
#   (position of red, position of green, position of blue, 3), counting from 0.
# e.g. LED colours blue, red, green -> red is 1, green is 2, blue is 0 -> (1, 2, 0, 3)
# Wiring: striped (5V) -> VBUS (pin 40), middle (DIN) -> GP2 (pin 4), right (GND) -> GND (pin 3).
from machine import Pin
from neopixel import NeoPixel

strand = NeoPixel(Pin(2), 15)
strand.ORDER = (0, 1, 2, 3)   # no reordering: raw wire order
strand.fill((0, 0, 0))
strand[0] = (30, 0, 0)        # 1st byte only
strand[1] = (0, 30, 0)        # 2nd byte only
strand[2] = (0, 0, 30)        # 3rd byte only
strand.write()
print("LED 1 = 1st byte, LED 2 = 2nd byte, LED 3 = 3rd byte. What colours are they?")
