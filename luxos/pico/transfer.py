"""Authenticated maintenance for the Lux Pico 2 W. Poll from the main loop."""
import hashlib
import machine
import os
import socket
import time
from ubinascii import hexlify, unhexlify

uid = hexlify(machine.unique_id()).decode()
board = os.uname().machine
server = None
previous = None
sequence = 0
session = None
job = None
sample = "{}"
limit = 50
moving = False


def digest(data):
    return hexlify(hashlib.sha256(data).digest()).decode()


def mac(data):
    return hashlib.sha256(outer + hashlib.sha256(inner + data).digest()).digest()


def start():
    global server, inner, outer, epoch
    with open(".transfer-key", "rb") as f:
        key = f.read()
    assert len(key) == 32
    padded = key + bytes(32)
    inner = bytes(x ^ 54 for x in padded)
    outer = bytes(x ^ 92 for x in padded)
    epoch = hexlify(os.urandom(16)).decode()
    server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server.bind(("0.0.0.0", 48320))
    server.setblocking(False)


def valid(name):
    return (name.endswith(".py") and 3 < len(name) <= 64
            and all(c in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_" for c in name[:-3])
            and name.lower() != "wifi_config.py")


def command(request):
    global session, job, limit
    op, _, arg = request.partition(" ")
    if op == "info":
        return uid + " " + board
    if op == "limit" and 0 <= int(arg) <= 100:
        limit = int(arg)
        return str(limit)
    if moving:
        raise ValueError("release A before maintenance")
    if op == "hash" and valid(arg):
        if arg not in os.listdir():
            return "absent"
        with open(arg, "rb") as f:
            return digest(f.read())
    if op == "begin":
        name, size, expected = arg.split()
        if (name != "RAM" and not valid(name)) or not 0 < int(size) <= 32768:
            raise ValueError("name or size")
        session = (name, int(size), expected, bytearray(), time.ticks_ms())
        return "ready"
    if op == "restart":
        job = "restart"
        return "restarting"
    if not session:
        raise ValueError("no upload")
    name, size, expected, buf, _ = session
    if op == "data":
        offset, chunk = arg.split()
        block = unhexlify(chunk)
        if int(offset) != len(buf) or len(buf) + len(block) > size:
            raise ValueError("offset")
        buf.extend(block)
        return str(len(buf))
    if op != "finish" or len(buf) != size or digest(buf) != expected:
        raise ValueError("incomplete")
    session = None
    source = bytes(buf).decode()
    compile(source, name, "exec")
    if name == "RAM":
        job = source
        return "queued"
    if name == "main.py" and "transfer.poll()" not in source:
        raise ValueError("missing maintenance hook")
    stage = ".transfer-stage"
    with open(stage, "wb") as f:
        f.write(buf)
    with open(stage, "rb") as f:
        if digest(f.read()) != expected:
            raise ValueError("flash verification")
    os.rename(stage, name)
    os.sync()
    return command("hash " + name)


def execute_job():
    global job
    source = job
    job = None
    if source == "restart":
        time.sleep_ms(150)
        machine.reset()
    if source:
        exec(source, {"__name__": "__main__"})


def poll():
    global sequence, previous, session
    if server is None:
        return
    if session and time.ticks_diff(time.ticks_ms(), session[-1]) > 120000:
        session = None
    try:
        packet, addr = server.recvfrom(1024)
    except OSError:
        return
    try:
        if len(packet) < 50:
            return
        body = packet[32:]
        tag = mac(body)
        diff = 0
        for i in range(32):
            diff |= tag[i] ^ packet[i]
        if diff:
            return
        nonce, ticket, request = body.decode().split("|", 2)
        if ticket == "?" and request == "sample":
            result = sample
        elif ticket == "?" and request == "info":
            result = command(request)
        elif previous and previous[0] == tag:
            server.sendto(previous[1], addr)
            return
        elif ticket == epoch + str(sequence):
            sequence += 1
            try:
                result = command(request)
            except Exception as exc:
                result = "error " + repr(exc)[:140]
        else:
            return
        reply = (nonce + "|" + epoch + str(sequence) + "|" + result).encode()
        response = mac(reply) + reply
        if ticket != "?":
            previous = (tag, response)
        server.sendto(response, addr)
        if job:
            execute_job()
    except Exception as exc:
        print("Maintenance:", type(exc).__name__)
