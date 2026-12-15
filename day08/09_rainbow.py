# Extra – a rainbow that turns round the ring (Ctrl+C to stop)
# Each LED is a different point on Day 6's colour wheel, and the whole
# rainbow shifts one step every frame.
# Wiring: ring facing forwards, top-right of the breadboard. Ring pins (labelled on the back):
#   1 DIN -> GP2 (pin 4), 2 5V -> red rail (VBUS, pin 40), 3 GND -> blue rail (GND, pin 3),
#   4 DOUT not connected. The Day 6 LEDs are out; the Day 7 slider stays.
# This ring takes ordinary R, G, B: (10, 0, 0) is red. It is BRIGHT: keep numbers low.
from machine import Pin
from neopixel import NeoPixel
import time

ring = NeoPixel(Pin(2), 12)
BRIGHTNESS = 0.06             # 0 to 1: the ring is very bright, start low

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

step = 0
try:
    while True:
        for led in range(12):
            ring[led] = wheel(step + led * 256 // 12)  # spread one wheel over 12 LEDs
        ring.write()
        step = (step + 2) % 256
        time.sleep_ms(20)
except KeyboardInterrupt:
    ring.fill((0, 0, 0))
    ring.write()
    print("Stopped, ring off")
