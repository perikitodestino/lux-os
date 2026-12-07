"""Stream MPU-6050 or MPU-6500 measurements from MicroPython over USB."""
from machine import I2C, Pin
from struct import unpack
from time import sleep_ms

bus = I2C(0, sda=Pin(4), scl=Pin(5), freq=100000)
address = 0x68

while True:
    try:
        identity = bus.readfrom_mem(address, 0x75, 1)[0]
        if identity not in (0x68, 0x70):
            print("IMU identity", identity)
            sleep_ms(1000)
            continue

        bus.writeto_mem(address, 0x6B, b"\x01")  # Wake and select the gyro clock.
        bus.writeto_mem(address, 0x1B, b"\x00\x00")  # ±250 °/s and ±2 g.
        sleep_ms(100)
        while True:
            ax, ay, az, _, gx, gy, gz = unpack(">7h", bus.readfrom_mem(address, 0x3B, 14))
            print("IMU sample", identity, ax, ay, az, gx, gy, gz)
            sleep_ms(100)
    except OSError:
        print("IMU missing")
        sleep_ms(1000)
