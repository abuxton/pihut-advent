# Extra – fade the block LED with PWM, like Day 1's breathe but on your own circuit
# (Ctrl+C to stop)
from machine import Pin, PWM
import time

red = PWM(Pin(14))
red.freq(1000)                # switch on/off 1000 times a second: too fast to see

try:
    while True:
        for duty in range(0, 65536, 1024):        # brighter...
            red.duty_u16(duty)
            time.sleep_ms(10)
        for duty in range(65535, -1, -1024):      # ...and dimmer
            red.duty_u16(duty)
            time.sleep_ms(10)
except KeyboardInterrupt:     # Ctrl+C lands here, so we can tidy up
    red.duty_u16(0)
    red.deinit()
    print("Stopped, LED off")
