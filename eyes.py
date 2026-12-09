from pyfirmata2 import Arduino
import time
import sys
from time import sleep

PORT = "/dev/ttyACM0"

WIDTH = 128
HEIGHT = 64
ADDRESS = 0x3C

I2C_CONFIG = 0x78
I2C_REQUEST = 0x76
board = Arduino(PORT)

def write(board, control, data):
    message = [ADDRESS, 0]  # Firmata I2C write
    for value in (control, *data):
        message.extend((value & 0x7F, value >> 7))
    board.send_sysex(0x76, message)

def make_pattern(eye_height=48):
    frame = bytearray(WIDTH * HEIGHT // 8)

    def pixel(x, y):
        if 0 <= x < WIDTH and 0 <= y < HEIGHT:
            frame[(y // 8) * WIDTH + x] |= 1 << (y % 8)

    def rectangle(x, y, width, height):
        for row in range(y, y + height):
            for col in range(x, x + width):
                pixel(col, row)

    center_y = 40
    y = center_y - eye_height // 2

    rectangle(32, y, 16, eye_height)
    rectangle(64, y, 16, eye_height)

    return frame

def send_frame(board, frame):
    for page in range(HEIGHT // 8):
        for x in range(0, WIDTH, 16):
            write(board, 0x00, [
                0xB0 | page,
                x & 0x0F,
                0x10 | (x >> 4)
            ])

            start = page * WIDTH + x
            write(board, 0x40, frame[start:start + 16])

            time.sleep(0.02)

    write(board, 0x00, [0xAF])
def animate(board, start, end, steps=10, duration=0.3):
    for i in range(steps + 1):
        t = i / steps

        # Smoothstep interpolation
        t = t * t * (3 - 2 * t)

        height = round(start + (end - start) * t)

        frame = make_pattern(height)
        send_frame(board, frame)

        if i < steps:
            time.sleep(duration / steps)

try:
    board.send_sysex(0x78, [0, 0])  # Enable I2C
    time.sleep(0.1)

    # Keep the screen off until the complete test pattern is in display RAM.
    write(board, 0x00, [
        0xAE, 0xD5, 0x80, 0xA8, HEIGHT - 1, 0xD3, 0x00, 0x40,
        0x8D, 0x14, 0x20, 0x02,  # Page addressing mode
        0xA1, 0xC8, 0xDA, 0x12 if HEIGHT == 64 else 0x02,
        0x81, 0x7F, 0xD9, 0xF1, 0xDB, 0x40, 0xA4, 0xA6,
    ])
    time.sleep(0.05)

    animate(board, 48, 8)
    time.sleep(1)
    animate(board, 8, 48)

    time.sleep(0.1)
finally:
    board.exit()
