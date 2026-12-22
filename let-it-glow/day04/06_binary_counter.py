# Extra – count 0 to 31 in binary on five LEDs (Ctrl+C to stop)
# Each segment is one bit: GP9 (segment 5) is worth 1, then GP10 = 2, GP11 = 4,
# GP12 = 8 and GP13 (segment 1) = 16.
from machine import Pin
import time

segments = [Pin(13, Pin.OUT), Pin(12, Pin.OUT), Pin(11, Pin.OUT),
            Pin(10, Pin.OUT), Pin(9, Pin.OUT)]

def show(number):
    # Light the segments that spell number in binary
    for i in range(5):
        bit = (number >> (4 - i)) & 1   # >> shifts the bits right; & 1 keeps the last one
        segments[i].value(bit)

try:
    while True:
        for n in range(32):             # five bits count 0 to 31
            show(n)
            print("{:2d} = {:05b}".format(n, n))   # e.g. 13 = 01101
            time.sleep(0.5)
except KeyboardInterrupt:
    show(0)
    print("Stopped, all off")
