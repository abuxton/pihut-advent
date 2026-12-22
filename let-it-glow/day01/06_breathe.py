# Explore – PWM: make the onboard LED fade in and out ("breathe")
from machine import Pin, PWM
import time

led = PWM(Pin(25))
led.freq(1000)

while True:
    for duty in range(0, 65536, 512):
        led.duty_u16(duty)
        time.sleep_ms(5)
    for duty in range(65535, -1, -512):
        led.duty_u16(duty)
        time.sleep_ms(5)
