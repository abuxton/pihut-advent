# Activity 1 – test each bar graph segment, one at a time
# Wiring: GP13 (pin 17), GP12 (pin 16), GP11 (pin 15), GP10 (pin 14), GP9 (pin 12)
#         -> bar graph anodes. Cathodes (flat-corner side) -> network resistor
#         -> its dot pin -> GND (pin 18)
from machine import Pin
import time

seg1 = Pin(13, Pin.OUT)
seg2 = Pin(12, Pin.OUT)
seg3 = Pin(11, Pin.OUT)
seg4 = Pin(10, Pin.OUT)
seg5 = Pin(9, Pin.OUT)

seg1.value(1); time.sleep(1)   # a ; lets you put two statements on one line
seg2.value(1); time.sleep(1)
seg3.value(1); time.sleep(1)
seg4.value(1); time.sleep(1)
seg5.value(1); time.sleep(1)

seg1.value(0)
seg2.value(0)
seg3.value(0)
seg4.value(0)
seg5.value(0)
print("All five segments tested")
