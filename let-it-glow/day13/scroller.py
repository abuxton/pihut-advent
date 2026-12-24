# Day 13 – Day 12.5's scroller, but it listens for messages from a Flipper Zero (BOOTSEL or Ctrl+C to stop)
# say.js on the Flipper sends a message down a wire; it's shown straight away and kept in message.txt.
# lights.js on the Flipper picks what the strand does; that's kept in lights.txt.
#   /tree /snow /present /star /bell /heart /cane /smile   become little pictures
#   /gift and /snowflake work too, and // gives a plain /
#   a | splits it: the part before goes on the top row, the part after on the bottom
# A row that fits in 16 characters sits still in the middle; a longer one scrolls.
# The strand twinkles warm white until lights.js picks something else.
# Needs lcd_api.py and pico_i2c_lcd.py on the Pico (from Day 12).
# Wiring: as Day 12. LCD GND -> pin 38, VCC -> VBUS (pin 40), SDA -> GP14 (pin 19), SCL -> GP15 (pin 20).
# Strand: striped 5V -> VBUS (pin 40), DIN -> GP2 (pin 4), GND -> pin 3.
# Flipper: 13 (TX) -> GP1 (pin 2), 14 (RX) -> GP0 (pin 1), GND -> GND. See the README for power.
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
        text = "No message yet /smile|Use the Flipper"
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

# The strand. Every colour here is at full strength, 50 at most as on Day 10;
# the brightness, 1 to 5, scales it down. 5 is as bright as Day 10.
COLOURS = {
    "red":    (50, 0, 0),
    "green":  (0, 50, 0),
    "blue":   (0, 0, 50),
    "gold":   (50, 30, 0),
    "purple": (30, 0, 50),
    "warm":   (50, 37, 16),   # the twinkle's warm white
    "cool":   (35, 40, 50),
}
# Lights that stay still: the colours repeat along the strand
SOLIDS = {
    "warm":      ["warm"],
    "red":       ["red"],
    "green":     ["green"],
    "blue":      ["blue"],
    "gold":      ["gold"],
    "purple":    ["purple"],
    "christmas": ["red", "green"],
    "festive":   ["red", "green", "gold"],
    "ice":       ["blue", "cool"],
    "off":       [],
}
# Lights that move. Each has a method of the same name in Lights below
PATTERNS = ["twinkle", "rainbow", "candy", "chase", "fire", "sparkle", "breathe"]

def wheel(pos):
    # A colour from round the rainbow: 0 is red, 85 green, 170 blue, back to red at 255
    pos = pos % 255
    if pos < 85:
        return (255 - pos * 3, pos * 3, 0)
    if pos < 170:
        pos -= 85
        return (0, 255 - pos * 3, pos * 3)
    pos -= 170
    return (pos * 3, 0, 255 - pos * 3)

class Lights:
    # What the strand is doing. step() is called every 50 ms and draws the next frame.
    def __init__(self, strand):
        self.strand = strand
        self.count = len(strand)
        self.name = "twinkle"
        self.level = 5
        self.restart()

    def restart(self):
        self.tick = 0
        self.glow = [0] * self.count               # twinkle and sparkle: how bright each LED is, fading
        self.tint = ["warm"] * self.count          # sparkle: which colour each LED fades in
        self.drawn = False                         # solids only need drawing once

    def choose(self, words):
        # "rainbow" picks a pattern, "level 3" the brightness. True if it made sense.
        parts = words.split()
        if len(parts) == 2 and parts[0] == "level" and parts[1] in "12345" and len(parts[1]) == 1:
            self.level = int(parts[1])
        elif len(parts) == 1 and (parts[0] in SOLIDS or parts[0] in PATTERNS):
            self.name = parts[0]
        else:
            return False
        self.restart()
        return True

    def load(self):
        # Last time's choice, from lights.txt: "rainbow 3"
        try:
            with open("lights.txt") as f:
                name, level = f.read().split()
        except (OSError, ValueError):
            return
        self.choose(name)
        self.choose("level " + level)

    def save(self):
        with open("lights.txt", "w") as f:
            f.write("{} {}".format(self.name, self.level))

    def dim(self, colour, part=1, whole=1):
        # A colour from COLOURS at the brightness, and at part/whole of that if it's fading:
        # dim(red) at level 5 is (50, 0, 0), at level 1 (10, 0, 0); dim(red, 1, 2) at level 5 is (25, 0, 0)
        return tuple(c * self.level * part // (5 * whole) for c in colour)

    def step(self):
        if self.name in SOLIDS:
            if not self.drawn:
                names = SOLIDS[self.name]
                for led in range(self.count):
                    self.strand[led] = self.dim(COLOURS[names[led % len(names)]]) if names else (0, 0, 0)   # "off" has none
                self.strand.write()
                self.drawn = True
        else:
            getattr(self, self.name)()
            self.strand.write()
        self.tick += 1

    def twinkle(self):
        # Warm white sparkles that fade: the scroller's old twinkle
        for led in range(self.count):
            self.glow[led] = max(self.glow[led] - 3, 0)
        if random.randint(0, 2) == 0:
            self.glow[random.randint(0, self.count - 1)] = 40
        for led in range(self.count):
            self.strand[led] = self.dim(COLOURS["warm"], self.glow[led], 50)

    def rainbow(self):
        # The whole rainbow along the strand, rolling round
        for led in range(self.count):
            self.strand[led] = self.dim(wheel(led * 255 // self.count + self.tick * 3), 50, 255)   # wheel goes to 255, not 50

    def candy(self):
        # Red and white stripes, three LEDs each, marching along
        shift = self.tick // 4
        for led in range(self.count):
            red = (led + shift) % 6 < 3
            self.strand[led] = self.dim(COLOURS["red"] if red else COLOURS["cool"])

    def chase(self):
        # A gold light runs along a dim green strand, with a tail behind it
        head = (self.tick // 2) % self.count
        for led in range(self.count):
            behind = (head - led) % self.count
            if behind < 4:
                self.strand[led] = self.dim(COLOURS["gold"], 4 - behind, 4)
            else:
                self.strand[led] = self.dim(COLOURS["green"], 1, 6)

    def fire(self):
        # Every LED flickers between red and orange, a little brighter or dimmer each time
        for led in range(self.count):
            heat = random.randint(25, 50)
            self.strand[led] = self.dim((heat, heat * random.randint(10, 40) // 100, 0))

    def sparkle(self):
        # Like twinkle, but each sparkle is red, green, gold or blue
        for led in range(self.count):
            self.glow[led] = max(self.glow[led] - 3, 0)
        if random.randint(0, 1) == 0:
            led = random.randint(0, self.count - 1)
            self.glow[led] = 50
            self.tint[led] = random.choice(["red", "green", "gold", "blue"])
        for led in range(self.count):
            self.strand[led] = self.dim(COLOURS[self.tint[led]], self.glow[led], 50)

    def breathe(self):
        # The whole strand glows up and fades, about 4 seconds a breath, a new colour each time
        names = ["red", "green", "gold", "blue", "purple"]
        breath = self.tick // 80
        step = self.tick % 80
        rise = step if step < 40 else 80 - step   # 0 up to 40 and back down
        self.strand.fill(self.dim(COLOURS[names[breath % len(names)]], rise, 40))

class Listener:
    # Lines down the wire from the Flipper:
    #   SAY Merry Christmas /tree     from say.js
    #   LIGHTS rainbow                from lights.js, or LIGHTS level 3 for the brightness
    def __init__(self):
        os.dupterm(None)          # if boot.py put the REPL on these pins, take them back
        # The pull-up keeps the pin quiet when no Flipper is plugged in
        rx = Pin(1, Pin.IN, Pin.PULL_UP)
        self.uart = UART(0, 115200, tx=Pin(0), rx=rx, rxbuf=512)
        self.heard = b""

    def line(self):
        # The next whole line, or None if there isn't one yet
        if self.uart.any():
            self.heard = (self.heard + self.uart.read())[-512:]
        if b"\n" not in self.heard:
            return None
        line, _, self.heard = self.heard.partition(b"\n")
        return "".join(chr(b) if b < 128 else "?" for b in line).strip()

    def answer(self, word):
        self.uart.write(word + "\n")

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
lights = Lights(strand)
lights.load()

lcd.clear()
ticks = 0
try:
    while True:
        heard = listener.line() or ""
        if heard.startswith("SAY ") and heard[4:].strip():
            said = heard[4:].strip()
            with open("message.txt", "w") as f:   # keep it, so it's still there after a restart
                f.write(said)
            rows = show(said)
            ticks = 0                             # put it on the screen straight away
            listener.answer("SAID")
        elif heard.startswith("LIGHTS "):
            if lights.choose(heard[7:]):          # an unknown one gets no answer, so the Flipper says so
                lights.save()
                print("Lights:", lights.name, "at", lights.level)
                listener.answer("LIT")
        # anything else is noise on the wire
        if ticks % (SCROLL_MS // 50) == 0:        # time to move the text along
            for number, row in enumerate(rows):
                lcd.move_to(0, number)
                lcd.putstr(row.window())
                row.step()
        lights.step()                             # the strand's next frame, every 50 ms
        ticks += 1
        pause(50)
except KeyboardInterrupt:
    strand.fill((0, 0, 0))
    strand.write()
    lcd.clear()
    print("Stopped, strand off")
