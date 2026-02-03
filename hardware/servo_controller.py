import serial
import time

# CHANGE THIS PORT
SERIAL_PORT = "/dev/ttyACM0"   # or /dev/ttyUSB0
BAUD_RATE = 9600

try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    time.sleep(2)
except:
    ser = None
    print("⚠️ Servo controller not connected")

def move_servo(pan, tilt):
    if ser:
        command = f"{pan},{tilt}\n"
        ser.write(command.encode())

