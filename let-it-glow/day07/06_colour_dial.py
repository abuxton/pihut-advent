# Extra – slide through the whole rainbow, on both LEDs (Ctrl+C to stop)
# Uses Day 6's ORDER fix, so colours are ordinary (R, G, B) here.
# Wiring: slider straddles the two joined breadboards.
#   single front leg -> GND (pin 28), top-left leg -> 3V3 OUT (pin 36, NOT the
#   red rail: that is 5 V since Day 6), top-right leg -> GP28 / ADC2 (pin 34).
# Day 6 LED 1 still on GP2 (data), with 5 V and GND from the rails.
# LED 2 data on GP5.
from machine import ADC, Pin
from neopixel import NeoPixel
import time

potentiometer = ADC(Pin(28))
leds = [NeoPixel(Pin(2), 1), NeoPixel(Pin(5), 1)]
for led in leds:
    led.ORDER = (0, 1, 2, 3)  # see let-it-glow/day06/06_rainbow.py for why
BRIGHTNESS = 0.3

def wheel(pos):
    # 0-255 around the colour wheel: red -> green -> blue -> red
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

try:
    while True:
        hue = potentiometer.read_u16() * 255 // 65535
        leds[0].fill(wheel(hue))
        leds[1].fill(wheel(hue + 128))    # LED 2 shows the opposite colour
        for led in leds:
            led.write()
        time.sleep_ms(30)
except KeyboardInterrupt:
    for led in leds:
        led.fill((0, 0, 0))
        led.write()
    print("Stopped, both off")
