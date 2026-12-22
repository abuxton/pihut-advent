# Explore – the BOOTSEL button doubles as a user input once MicroPython is running
import rp2, time
from machine import Pin

led = Pin(25, Pin.OUT)
print("Press the BOOTSEL button (Ctrl+C to stop)")
presses = 0
was_down = False
while True:
    down = rp2.bootsel_button() == 1
    led.value(down)
    if down and not was_down:
        presses += 1
        print("Pressed!", presses)
    was_down = down
    time.sleep_ms(20)
