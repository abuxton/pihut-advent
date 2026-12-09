# Extra – read the five switches as one binary number, 0 to 31 (Ctrl+C to stop)
# Day 4's binary counter, the other way round: you set the bits, the Pico does the sum.
# Switch 1 is worth 16, switch 2 8, switch 3 4, switch 4 2, switch 5 1.
# Set SECRET and find it: the bar graph flashes when you hit it.
# Wiring: 3V3 rail -> top leg of each DIP switch; bottom legs ->
#   switch 1 GP6 (pin 9), 2 GP5 (pin 7), 3 GP4 (pin 6), 4 GP3 (pin 5), 5 GP2 (pin 4)
from machine import Pin
import time

dips = [Pin(p, Pin.IN, Pin.PULL_DOWN) for p in (6, 5, 4, 3, 2)]
segments = [Pin(p, Pin.OUT) for p in (13, 12, 11, 10, 9)]
SECRET = 25

def read_number():
    n = 0
    for dip in dips:
        n = n * 2 + dip.value()   # shift left one place, add the next bit
    return n

def celebrate():
    for _ in range(5):
        for led in segments:
            led.toggle()
        time.sleep(0.15)

last = None
try:
    while True:
        n = read_number()
        if n != last:             # only print when something changes
            print("{:05b} = {:2d}".format(n, n))
            if n == SECRET:
                print("You found the secret number!")
                celebrate()
            last = n
        for dip, led in zip(dips, segments):
            led.value(dip.value())
        time.sleep_ms(50)
except KeyboardInterrupt:
    for led in segments:
        led.value(0)
    print("Stopped, all off")
