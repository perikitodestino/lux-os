"""Report amplitude and comparator activity in 50 ms windows."""
from machine import ADC, Pin
from time import ticks_us, ticks_diff

def read_sound():
    adc = ADC(Pin(26))
    digital = Pin(17, Pin.IN)
    previous = digital.value()
    while True:
        started = ticks_us()
        low, high, edges = 65535, 0, 0
        while ticks_diff(ticks_us(), started) < 50000:
            value = adc.read_u16()
            low = min(low, value)
            high = max(high, value)
            level = digital.value()
            if level != previous:
                edges += 1
                previous = level
        print("SOUND", low, high, previous, edges)
