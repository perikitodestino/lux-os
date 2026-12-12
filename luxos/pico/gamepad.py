"""BLE HID input for the GameSir G7 Pro 8K in Android mode."""
import bluetooth
from time import ticks_add, ticks_diff, ticks_ms

HID = bluetooth.UUID(0x1812)
REPORT = bluetooth.UUID(0x2a4d)
CCCD = bluetooth.UUID(0x2902)
NAME = b"gamesir-g7 pro 8k"
FACE_BUTTONS = (("A", 0x01), ("B", 0x02), ("X", 0x08), ("Y", 0x10))


def matches(payload):
    index = 0
    while index + 1 < len(payload):
        size = payload[index]
        end = index + size + 1
        if not size or end > len(payload):
            break
        if payload[index + 1] in (8, 9) and bytes(payload[index + 2:end]).lower() == NAME:
            return True
        index = end
    return False


class Gamepad:
    def __init__(self):
        self.ble = bluetooth.BLE()
        self.ble.active(True)
        self.ble.irq(self._irq)
        self.peer = None
        self.conn = None
        self.phase = "searching"
        self.report = None
        self.report_at = None
        self.link_id = 0
        self.events = []
        self.handles = []
        self.inputs = set()
        self.descriptors = []
        self.service = None
        self.deadline = ticks_ms()
        self.error = None

    def _irq(self, event, data):
        if event == 5:
            if self.phase == "scanning" and self.peer is None and matches(data[4]):
                self.peer = (data[0], bytes(data[1]))
        elif event == 9:
            self.service = (data[1], data[2])
        elif event == 11:
            if data[4] == REPORT and data[3] & 16 and data[2] < data[1]:
                self.handles.append((data[2], data[1]))
        elif event == 13:
            if data[2] == CCCD:
                self.descriptors.append(data[1])
        elif event == 18:
            if data[0] == self.conn and data[1] in self.inputs and len(data[2]) == 10:
                self.report = bytes(data[2])
                self.report_at = ticks_ms()
        elif event == 6:
            self.events.append((6, None, None))
        elif event in (7, 8, 10, 12, 14, 17):
            self.events.append((event, data[0], data[-1] if event in (10, 12, 14, 17) else None))

    def _reset(self, now):
        self.phase = "searching"
        self.deadline = ticks_add(now, 500)
        self.report = self.report_at = None
        self.peer = self.conn = self.service = None
        self.inputs.clear()
        self.handles.clear()
        self.descriptors.clear()
        self.events.clear()
        self.ble.active(False)
        self.ble.active(True)

    def _discover_next(self):
        if not self.handles:
            if not self.inputs:
                raise RuntimeError("HID report unavailable")
            self.phase = "connected"
            return
        self.current, end = self.handles.pop(0)
        self.descriptors.clear()
        self.ble.gattc_discover_descriptors(self.conn, self.current, end)

    def poll(self, now):
        try:
            self._poll(now)
        except (OSError, RuntimeError) as error:
            self.error = str(error)
            self._reset(now)

    def _poll(self, now):
        while self.events:
            event, handle, status = self.events.pop(0)
            if event == 8:
                self._reset(now)
                return
            if event == 6 and self.phase in ("scanning", "scan-stop"):
                if self.peer is None:
                    self.phase = "searching"
                    self.deadline = now
                else:
                    self.phase = "connecting"
                    self.deadline = ticks_add(now, 12000)
                    self.ble.gap_connect(*self.peer)
            elif event == 7:
                self.link_id += 1
                self.error = None
                self.phase = "discovering"
                self.conn = handle
                self.deadline = ticks_add(now, 12000)
                self.ble.gattc_discover_services(handle, HID)
            elif event == 10 and status == 0 and self.service:
                self.ble.gattc_discover_characteristics(self.conn, *self.service)
            elif event == 12 and status == 0:
                self._discover_next()
            elif event == 14:
                if status == 0 and self.descriptors:
                    self.inputs.add(self.current)
                    self.ble.gattc_write(self.conn, self.descriptors[0], b"\x01\x00", 1)
                else:
                    self._discover_next()
            elif event == 17:
                if status != 0:
                    self.inputs.discard(self.current)
                self._discover_next()
        if self.phase == "scanning" and self.peer is not None:
            self.phase = "scan-stop"
            self.ble.gap_scan(None)
        if self.phase != "connected" and ticks_diff(now, self.deadline) >= 0:
            if self.phase != "searching":
                self.error = self.phase + ": timeout"
                self._reset(now)
                return
            self.phase = "scanning"
            self.deadline = ticks_add(now, 5500)
            self.ble.gap_scan(4500, 30000, 30000, True)
