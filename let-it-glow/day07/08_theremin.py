# Extra – slider theremin: the slider sets the pitch (Ctrl+C to stop)
# Needs ONE extra part, not in the calendar: a PASSIVE piezo buzzer.
# (An ACTIVE buzzer only beeps at one fixed pitch.) The Pico H has no speaker.
# Wiring: GP15 (pin 20) -> buzzer leg, other leg -> GND (pin 18).
#   A 100 ohm resistor in series (Day 2's) is a sensible extra but optional.
# The slider stays on GP28 (pin 34), 3V3 OUT (pin 36) and GND (pin 28).
from machine import ADC, Pin, PWM
import time

potentiometer = ADC(Pin(28))
buzzer = PWM(Pin(15))
LOW_HZ = 200                  # bottom of the slider: a low hum
HIGH_HZ = 2000                # top of the slider: a high squeak

try:
    while True:
        reading = potentiometer.read_u16()
        # Same scaling idea as Activity 3, but to a frequency instead of 0-255
        buzzer.freq(LOW_HZ + reading * (HIGH_HZ - LOW_HZ) // 65535)
        buzzer.duty_u16(32768)   # on half the time: a square wave, the loudest tone
        time.sleep_ms(20)
except KeyboardInterrupt:
    buzzer.duty_u16(0)           # silence
    buzzer.deinit()
    print("Quiet again")
