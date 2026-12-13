import logging
from pathlib import Path
import re
import time

import serial


LOG = logging.getLogger("lux.conversacion")
LINE = re.compile(rb"LUX1 (\d{1,12}) ([01])")


def run_button(port, stop, controller):
    try:
        while not stop.is_set():
            if not Path(port).exists():
                stop.wait(0.7)
                continue
            try:
                with serial.Serial(port, 115200, timeout=0.06, write_timeout=0.5, exclusive=True) as usb:
                    LOG.info("Pico conectada: %s", port)
                    last_packet = time.monotonic()
                    pending = bytearray()
                    while not stop.is_set():
                        pending.extend(usb.read(usb.in_waiting or 1))
                        while b"\n" in pending:
                            line, _, tail = pending.partition(b"\n")
                            pending = bytearray(tail)
                            match = LINE.fullmatch(line.strip())
                            if match:
                                last_packet = time.monotonic()
                                sequence = int(match[1])
                                if controller.event(sequence, match[2] == b"1"):
                                    usb.write(f"LED {sequence}\n".encode())
                        if len(pending) > 1024:
                            pending.clear()
                        if time.monotonic() - last_packet > 2:
                            raise serial.SerialException("Sin estado reciente de la Pico")
                        controller.completed()
            except (OSError, RuntimeError) as error:
                LOG.warning("Conexión o captura: %s", error)
                try:
                    controller.disconnect()
                except RuntimeError as cleanup:
                    LOG.warning("Al cerrar la captura: %s", cleanup)
                stop.wait(0.7)
            controller.completed()
    finally:
        controller.disconnect()
