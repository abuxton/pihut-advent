# Day 12.5 – your own message, scrolling on the LCD, with Christmas emoticons (BOOTSEL or Ctrl+C to stop)
# The message lives on the Pico in message.txt; say.sh on your computer writes it there.
#   /tree /snow /present /star /bell /heart /cane /smile   become little pictures
#   /gift and /snowflake work too, and // gives a plain /
#   a | splits it: the part before goes on the top row, the part after on the bottom
# A row that fits in 16 characters sits still in the middle; a longer one scrolls.
# The strand twinkles warm white while it runs.
# While it runs it also listens on GP0/GP1 for new messages from a Flipper Zero (flipper/say.js).
# Needs lcd_api.py and pico_i2c_lcd.py on the Pico (from Day 12).
# Wiring: as Day 12. LCD GND -> pin 38, VCC -> VBUS (pin 40), SDA -> GP14 (pin 19), SCL -> GP15 (pin 20).
# Strand: striped 5V -> VBUS (pin 40), DIN -> GP2 (pin 4), GND -> pin 3.
# Flipper (optional): 13 (TX) -> GP1 (pin 2), 14 (RX) -> GP0 (pin 1), GND -> GND. See the README for power.
from machine import Pin, I2C, UART
from neopixel import NeoPixel
from pico_i2c_lcd import I2cLcd
import os
import random
import rp2
import time

SCROLL_MS = 300   # how long each step of the scroll stays up: smaller is faster
WIDTH = 16

def pause(ms):
    # Wait ms milliseconds, checking the Pico's BOOTSEL button every 10 ms.
    # Pressing it stops the script just like Ctrl+C: the except below tidies up.
    for _ in range(max(ms // 10, 1)):
        if rp2.bootsel_button():
            raise KeyboardInterrupt
        time.sleep_ms(min(ms, 10))

# The emoticons: 8 rows of 5 dots each, 1 = lit. The LCD has room for 8, slots 0 to 7.
# The first three are Day 12's.
EMOTICONS = {
    "tree":    [0b00100, 0b01110, 0b00100, 0b01110, 0b11111, 0b01110, 0b11111, 0b00100],
    "snow":    [0b00000, 0b10101, 0b01110, 0b11011, 0b01110, 0b10101, 0b00000, 0b00000],
    "present": [0b01010, 0b00100, 0b11111, 0b10101, 0b11111, 0b10101, 0b11111, 0b00000],
    "star":    [0b00100, 0b00100, 0b11111, 0b01110, 0b01010, 0b10001, 0b00000, 0b00000],
    "bell":    [0b00100, 0b01110, 0b01110, 0b01110, 0b11111, 0b00000, 0b00100, 0b00000],
    "heart":   [0b00000, 0b01010, 0b11111, 0b11111, 0b01110, 0b00100, 0b00000, 0b00000],
    "cane":    [0b01110, 0b10001, 0b10001, 0b10000, 0b10000, 0b10000, 0b10000, 0b00000],
    "smile":   [0b00000, 0b01010, 0b01010, 0b00000, 0b10001, 0b01110, 0b00000, 0b00000],
}
ORDER = ["tree", "snow", "present", "star", "bell", "heart", "cane", "smile"]   # slot 0 to 7
ALIASES = {"gift": "present", "snowflake": "snow"}
SLOT = {name: chr(n) for n, name in enumerate(ORDER)}

def to_lcd(text):
    # Swap /words for emoticons, and anything the LCD can't show for "?".
    out = ""
    i = 0
    while i < len(text):
        c = text[i]
        if c == "/":
            if text[i + 1:i + 2] == "/":          # "//" is a plain slash
                out += "/"
                i += 2
                continue
            j = i + 1
            while j < len(text) and text[j].isalpha():
                j += 1
            word = text[i + 1:j].lower()
            word = ALIASES.get(word, word)
            if word in SLOT:
                out += SLOT[word]
                i = j
                continue
        if c in "\r\n\t":
            c = " "
        elif not (32 <= ord(c) < 127):            # the LCD only knows plain ASCII (and our 8)
            c = "?"
        out += c
        i += 1
    return out

def read_message():
    try:
        with open("message.txt") as f:
            text = f.read().strip()
    except OSError:
        text = ""
    if not text:
        text = "No message yet /smile|run say.sh"
    return text

def split_rows(text):
    top, _, bottom = text.partition("|")
    return to_lcd(top.strip()), to_lcd(bottom.strip())

class Row:
    # One row of the screen: still and centred if it fits, scrolling if it doesn't
    def __init__(self, text):
        self.scrolls = len(text) > WIDTH
        self.text = text + " " * 4 if self.scrolls else "{:^16}".format(text)
        self.start = 0

    def window(self):
        if not self.scrolls:
            return self.text
        loop = self.text * 2                      # wrap round: the end runs into the start
        return loop[self.start:self.start + WIDTH]

    def step(self):
        if self.scrolls:
            self.start = (self.start + 1) % len(self.text)

class Listener:
    # Messages down the wire from the Flipper. Each is one line: SAY Merry Christmas /tree
    def __init__(self):
        os.dupterm(None)          # if boot.py put the REPL on these pins, take them back
        # The pull-up keeps the pin quiet when no Flipper is plugged in
        rx = Pin(1, Pin.IN, Pin.PULL_UP)
        self.uart = UART(0, 115200, tx=Pin(0), rx=rx, rxbuf=512)
        self.heard = b""

    def message(self):
        # A new message, or None if there isn't a whole one yet
        if self.uart.any():
            self.heard = (self.heard + self.uart.read())[-512:]
        if b"\n" not in self.heard:
            return None
        line, _, self.heard = self.heard.partition(b"\n")
        if not line.startswith(b"SAY "):          # noise on the wire
            return None
        return "".join(chr(b) if b < 128 else "?" for b in line[4:]).strip()

    def answer(self):
        self.uart.write("SAID\n")

def show(text):
    # Print the message, and make its two rows
    top, bottom = split_rows(text)
    print("Top:   ", top)
    print("Bottom:", bottom)
    return [Row(top), Row(bottom)]

i2c = I2C(1, sda=Pin(14), scl=Pin(15), freq=400000)
lcd = I2cLcd(i2c, 0x27, 2, 16)   # some backpacks are 0x3F: see Day 12's scan
strand = NeoPixel(Pin(2), 15)
strand.ORDER = (2, 1, 0, 3)  # my strand is BGR; delete this line if yours shows red without it

for n, name in enumerate(ORDER):
    lcd.custom_char(n, EMOTICONS[name])

listener = Listener()
rows = show(read_message())

lcd.clear()
levels = [0] * 15
ticks = 0
try:
    while True:
        said = listener.message()
        if said:
            with open("message.txt", "w") as f:   # keep it, so it's still there after a restart
                f.write(said)
            rows = show(said)
            ticks = 0                             # put it on the screen straight away
            listener.answer()
        if ticks % (SCROLL_MS // 50) == 0:        # time to move the text along
            for number, row in enumerate(rows):
                lcd.move_to(0, number)
                lcd.putstr(row.window())
                row.step()
        for led in range(15):                     # twinkle, every 50 ms
            levels[led] = max(levels[led] - 3, 0)
        if random.randint(0, 2) == 0:
            levels[random.randint(0, 14)] = 40
        for led in range(15):
            b = levels[led]
            strand[led] = (b, b * 3 // 4, b // 3)
        strand.write()
        ticks += 1
        pause(50)
except KeyboardInterrupt:
    strand.fill((0, 0, 0))
    strand.write()
    lcd.clear()
    print("Stopped, strand off")
