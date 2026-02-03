import serial
import time

SERIAL_PORT = "/dev/ttyACM0"  # adjust if needed
BAUD_RATE = 9600

try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    time.sleep(2)
    print("👁 Eye controller connected")
except:
    ser = None
    print("⚠️ Eye controller not connected")

def send_eye_command(cmd):
    if ser:
        ser.write(f"{cmd}\n".encode())

