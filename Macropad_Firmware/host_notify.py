import serial
import time

port = "COM5"   # change to your correct port
ser = serial.Serial(port, 115200)

def run_animation():
    ser.write(b"RUN_START\n")
    time.sleep(3)
    ser.write(b"RUN_END\n")

def show_error():
    ser.write(b"ERROR\n")

run_animation()
