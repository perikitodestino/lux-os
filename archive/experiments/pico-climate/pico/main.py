import dht
import json
import network
import socket
import time
from machine import Pin
from wifi_config import SSID, PASSWORD

sensor = dht.DHT11(Pin(16))
measurement_switch = Pin(17, Pin.IN, Pin.PULL_UP)
wlan = network.WLAN()
cached = None
last_measurement = None


def connect():
    wlan.active(True)
    if not wlan.isconnected():
        wlan.disconnect()
        wlan.connect(SSID, PASSWORD)
        for _ in range(30):
            if wlan.isconnected():
                break
            time.sleep_ms(500)
    return wlan.isconnected()


def reading():
    global cached, last_measurement
    if measurement_switch.value():
        last_measurement = None
        return None
    now = time.ticks_ms()
    if last_measurement is None or time.ticks_diff(now, last_measurement) >= 2100:
        sensor.measure()
        cached = {
            "sensor": "DHT11-GP16",
            "temperature": sensor.temperature(),
            "humidity": sensor.humidity(),
        }
        last_measurement = time.ticks_ms()
    return cached


def reply(client, status, value):
    body = json.dumps(value).encode()
    client.write((
        "HTTP/1.1 {}\r\nContent-Type: application/json\r\n"
        "Content-Length: {}\r\nConnection: close\r\n\r\n"
    ).format(status, len(body)).encode())
    client.write(body)


def serve():
    listener = socket.socket()
    try:
        listener.bind(("0.0.0.0", 8080))
        listener.listen(2)
        listener.settimeout(2)
        print("DHT11 HTTP", wlan.ifconfig()[0], 8080)
        while wlan.isconnected():
            try:
                client, _ = listener.accept()
            except OSError:
                continue
            try:
                client.settimeout(2)
                request = client.readline(512).split()
                if len(request) != 3 or request[0] != b"GET" or request[1] not in (b"/dht11", b"/status"):
                    reply(client, "404 Not Found", {"error": "Not found"})
                    continue
                # Consume the request headers before closing the connection.
                for _ in range(24):
                    header = client.readline(512)
                    if header in (b"\r\n", b"\n", b""):
                        break
                if request[1] == b"/status":
                    reply(client, "200 OK", {"paused": bool(measurement_switch.value())})
                    continue
                try:
                    value = reading()
                except OSError:
                    reply(client, "503 Service Unavailable", {"error": "DHT11 did not respond"})
                else:
                    if value is None:
                        reply(client, "409 Conflict", {"status": "paused"})
                    else:
                        reply(client, "200 OK", value)
            except OSError:
                pass
            finally:
                client.close()
    finally:
        listener.close()


while True:
    try:
        if connect():
            serve()
    except OSError as error:
        print("DHT11 Wi-Fi", error)
    time.sleep(3)
