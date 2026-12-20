"""Measure BMP180 pressure and temperature and DHT11 temperature and humidity."""


def compensate(calibration, raw_temp, raw_pressure, oversampling):
    ac1, ac2, ac3, ac4, ac5, ac6, b1, b2, _mb, mc, md = calibration
    x1 = ((raw_temp - ac6) * ac5) >> 15
    # Match the signed division in Bosch's reference calculation.
    numerator, denominator = mc << 11, x1 + md
    x2 = abs(numerator) // abs(denominator)
    if (numerator < 0) != (denominator < 0):
        x2 = -x2
    b5 = x1 + x2
    temperature = (b5 + 8) >> 4
    b6 = b5 - 4000

    x1 = (b2 * ((b6 * b6) >> 12)) >> 11
    x2 = (ac2 * b6) >> 11
    b3 = ((((ac1 * 4) + x1 + x2) << oversampling) + 2) >> 2

    x1 = (ac3 * b6) >> 13
    x2 = (b1 * ((b6 * b6) >> 12)) >> 16
    x3 = (x1 + x2 + 2) >> 2
    b4 = (ac4 * (x3 + 32768)) >> 15
    b7 = (raw_pressure - b3) * (50000 >> oversampling)
    pressure = (b7 * 2) // b4 if b7 < 0x80000000 else (b7 // b4) * 2

    x1 = pressure >> 8
    x1 = (x1 * x1 * 3038) >> 16
    x2 = (-7357 * pressure) >> 16
    return temperature, pressure + ((x1 + x2 + 3791) >> 4)


def run():
    from dht import DHT11
    from machine import I2C, Pin
    from struct import unpack
    from time import sleep_ms, ticks_add, ticks_diff, ticks_ms

    wait = globals().get("touch_wait", sleep_ms)
    bus = I2C(0, sda=Pin(4), scl=Pin(5), freq=100_000, timeout=10000)
    address = 0x77
    oversampling = 3
    calibration = None

    humidity_sensor = DHT11(Pin(21))
    next_humidity_reading = ticks_ms()

    while True:
        now = ticks_ms()
        if ticks_diff(now, next_humidity_reading) >= 0:
            next_humidity_reading = ticks_add(now, 2500)
            try:
                humidity_sensor.measure()
                print("DHT11 sample", humidity_sensor.temperature(), humidity_sensor.humidity())
            except OSError:
                print("DHT11 missing")

        try:
            if calibration is None:
                identity = bus.readfrom_mem(address, 0xD0, 1)[0]
                if identity != 0x55:
                    print("BMP180 identity", identity)
                    wait(1000)
                    continue
                calibration = unpack(">hhhHHHhhhhh", bus.readfrom_mem(address, 0xAA, 22))
                if any(value in (0, -1, 0xFFFF) for value in calibration):
                    raise ValueError("Invalid calibration")
            bus.writeto_mem(address, 0xF4, b"\x2e")
            wait(5)
            raw_temp = unpack(">H", bus.readfrom_mem(address, 0xF6, 2))[0]
            bus.writeto_mem(address, 0xF4, bytes([0x34 | (oversampling << 6)]))
            wait(26)
            raw_pressure = int.from_bytes(bus.readfrom_mem(address, 0xF6, 3), "big")
            raw_pressure >>= 8 - oversampling
            temperature, pressure = compensate(calibration, raw_temp, raw_pressure, oversampling)
            print("BMP180 sample", temperature, pressure)
        except OSError:
            calibration = None
            print("BMP180 missing")
        except (ValueError, ZeroDivisionError):
            calibration = None
            print("BMP180 calibration")
        wait(470)


if __name__ == "__main__":
    run()
