# Extra – the slider as a gauge: 0 to 12 LEDs, green to amber to red (Ctrl+C to stop)
# Like Day 4's bar graph, but round.
# Wiring: ring facing forwards, top-right of the breadboard. Ring pins (labelled on the back):
#   1 DIN -> GP2 (pin 4), 2 5V -> red rail (VBUS, pin 40), 3 GND -> blue rail (GND, pin 3),
#   4 DOUT not connected. The Day 6 LEDs are out; the Day 7 slider stays.
# This ring takes ordinary R, G, B: (10, 0, 0) is red. It is BRIGHT: keep numbers low.
# Slider (from Day 7): front leg -> GND (pin 28), top-left -> 3V3 OUT (pin 36, NOT the
#   red rail), top-right -> GP28 / ADC2 (pin 34).
from machine import ADC, Pin
from neopixel import NeoPixel
import time

ring = NeoPixel(Pin(2), 12)
slider = ADC(Pin(28))
LOW = 1000                    # use the ends you measured on Day 7
HIGH = 64500

def level():
    total = 0
    for _ in range(8):        # average 8 readings to stop it twitching
        total += slider.read_u16()
    reading = total // 8
    if reading <= LOW:
        return 0
    if reading >= HIGH:
        return 12
    return round((reading - LOW) * 12 / (HIGH - LOW))

def colour(led):
    if led < 6:
        return (0, 10, 0)     # green
    if led < 9:
        return (10, 5, 0)     # amber
    return (12, 0, 0)         # red

last = -1
try:
    while True:
        n = level()
        if n != last:
            for led in range(12):
                ring[led] = colour(led) if led < n else (0, 0, 0)
            ring.write()
            print(n, "of 12")
            last = n
        time.sleep_ms(30)
except KeyboardInterrupt:
    ring.fill((0, 0, 0))
    ring.write()
    print("Stopped, ring off")
