"""Read the HC-SR501 on GP8 for a 40-second bench test."""
from machine import Pin
from time import sleep_ms, ticks_diff, ticks_ms

pir = Pin(8, Pin.IN)
start = ticks_ms()
previous = pir.value()
print("PIR", 0, previous)

while ticks_diff(ticks_ms(), start) < 40000:
    elapsed = ticks_diff(ticks_ms(), start)
    level = pir.value()
    if level != previous:
        print("PIR", elapsed, level)
        previous = level
    sleep_ms(20)

print("PIR", "END", previous)
