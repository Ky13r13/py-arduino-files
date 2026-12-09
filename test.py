import time
from pyfirmata2 import Arduino

board = Arduino("/dev/ttyACM0")
try:
    board.send_sysex(0x78, [0, 0])                 # Enable I²C
    time.sleep(0.1)
    board.send_sysex(0x76, [0x3C, 0, 0, 0, 0x2E, 0])  # Stop SSD1306 scroll
    time.sleep(0.2)
finally:
    board.exit()
