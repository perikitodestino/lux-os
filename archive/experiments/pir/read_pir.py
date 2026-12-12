from machine import Pin
from time import sleep_ms, ticks_diff, ticks_ms

pir = Pin(8, Pin.IN)
led = Pin(20, Pin.OUT, value=0)
start = ticks_ms()
previous = None
try:
    while ticks_diff(ticks_ms(), start) < 60000:
        elapsed = ticks_diff(ticks_ms(), start)
        level = pir.value()
        if level != previous:
            led.value(level)
            print("PIR", elapsed, level)
            previous = level
        sleep_ms(20)
    print("PIR END", previous)
finally:
    led.off()
