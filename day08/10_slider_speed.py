# Extra – the Day 7 slider sets how fast a light spins (Ctrl+C to stop)
# WARNING: very fast at one end of the slider.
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

led = 0
try:
    while True:
        # 0-65535 becomes a delay of 20 ms (fast) to about 500 ms (slow)
        delay = 20 + slider.read_u16() * 480 // 65535
        ring.fill((0, 0, 0))
        ring[led] = (0, 10, 4)
        ring[(led - 1) % 12] = (0, 2, 1)  # a dim tail; % 12 wraps -1 round to 11
        ring.write()
        led = (led + 1) % 12
        time.sleep_ms(delay)
except KeyboardInterrupt:
    ring.fill((0, 0, 0))
    ring.write()
    print("Stopped, ring off")
