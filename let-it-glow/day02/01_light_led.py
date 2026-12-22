# Activity 1 – light the block LED
# Wiring: GP14 (physical pin 19) -> 100 ohm resistor -> LED anode (+, the leg on
#         the side with the text) ... LED cathode (-) -> GND (physical pin 18)
from machine import Pin

blockLED = Pin(14, Pin.OUT)   # GP14 is an output: we drive it HIGH or LOW

blockLED.value(1)             # 1 = HIGH = 3.3 V on the pin, so current flows and the LED lights
print("Block LED on!")
