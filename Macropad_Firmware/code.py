import board
import keypad
import neopixel
import usb_cdc
import time
import supervisor

### =========================
### HARDWARE PIN DEFINITIONS
### =========================

# Matrix pins from your schematic
row_pins = (board.GP9, board.GP10, board.GP11)
col_pins = (board.GP0, board.GP7, board.GP6)

# LED (SK6812 MINI)
NUM_LEDS = 2
led = neopixel.NeoPixel(board.A0, NUM_LEDS, brightness=0.3, auto_write=False)

### =========================
### LED ANIMATION FUNCTIONS
### =========================

def led_power_on():
    for b in range(0, 50):
        led.fill((b, 0, b))
        led.show()
        time.sleep(0.01)

def led_keypress():
    led[1] = (0, 50, 0)
    led.show()
    time.sleep(0.1)
    led[1] = (0, 0, 0)
    led.show()

def led_error():
    for _ in range(4):
        led.fill((80, 0, 0))
        led.show()
        time.sleep(0.1)
        led.fill((0, 0, 0))
        led.show()
        time.sleep(0.1)

def rainbow_cycle(wait=0.02):
    for j in range(255):
        for i in range(NUM_LEDS):
            rc_index = (i * 256 // NUM_LEDS) + j
            led[i] = wheel(rc_index & 255)
        led.show()
        time.sleep(wait)

def wheel(pos):
    if pos < 85:
        return (pos * 3, 255 - pos * 3, 0)
    if pos < 170:
        pos -= 85
        return (255 - pos * 3, 0, pos * 3)
    pos -= 170
    return (0, pos * 3, 255 - pos * 3)

### =========================
### KEY MATRIX SETUP
### =========================

km = keypad.KeyMatrix(
    row_pins=row_pins,
    column_pins=col_pins,
    columns_to_anodes=False
)

### =========================
### USB SERIAL FOR PC → MACROPAD EVENTS
### =========================

serial = usb_cdc.data

def check_host_commands():
    if serial and serial.in_waiting:
        msg = serial.readline().decode().strip()

        if msg.startswith("RUN_START"):
            rainbow_cycle(0.005)

        elif msg.startswith("RUN_END"):
            led.fill((0, 40, 0))
            led.show()

        elif msg.startswith("ERROR"):
            led_error()

        elif msg.startswith("ANIM:rainbow"):
            rainbow_cycle()

        elif msg.startswith("CLEAR"):
            led.fill((0, 0, 0))
            led.show()

### =========================
### KEY → ACTION MAPPING
### =========================

# 3×3 = 9 keys
keymap = [
    "COPY", "PASTE", "UNDO",
    "BUILD", "RUN", "SAVE",
    "CUT", "REDO", "CUSTOM"
]

import usb_hid
from adafruit_hid.keyboard import Keyboard
from adafruit_hid.keycode import Keycode

kbd = Keyboard(usb_hid.devices)

def run_macro(name):
    if name == "COPY":
        kbd.send(Keycode.CONTROL, Keycode.C)

    elif name == "PASTE":
        kbd.send(Keycode.CONTROL, Keycode.V)

    elif name == "UNDO":
        kbd.send(Keycode.CONTROL, Keycode.Z)

    elif name == "REDO":
        kbd.send(Keycode.CONTROL, Keycode.Y)

    elif name == "SAVE":
        kbd.send(Keycode.CONTROL, Keycode.S)

    elif name == "CUT":
        kbd.send(Keycode.CONTROL, Keycode.X)

    elif name == "RUN":
        kbd.send(Keycode.F5)

    elif name == "BUILD":
        kbd.send(Keycode.F7)

    elif name == "CUSTOM":
        serial.write(b"Hello from MacroPad!\n")

### =========================
### STARTUP ANIMATION
### =========================
led_power_on()

### =========================
### MAIN LOOP
### =========================
print("Macropad ready")

while True:
    event = km.events.get()
    check_host_commands()

    if event:
        if event.pressed:
            key_id = event.key_number
            led_keypress()
            run_macro(keymap[key_id])
