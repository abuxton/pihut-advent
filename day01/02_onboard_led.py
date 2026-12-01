# Guide activity 3 – turn on the onboard LED (GPIO 25 on the Pico H)
from machine import Pin

onboardLED = Pin(25, Pin.OUT)
onboardLED.value(1)
print("Light on")
