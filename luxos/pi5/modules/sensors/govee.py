"""Govee OpenAPI power control for a single configured H6008."""
import json
import time
from urllib.request import Request, urlopen
from uuid import uuid4


class GoveeError(Exception):
    pass


class Bulb:
    def __init__(self, key, device):
        self.key = key
        self.device = device

    def request(self, action, **fields):
        body = {
            "requestId": str(uuid4()),
            "payload": {"sku": "H6008", "device": self.device, **fields},
        }
        request = Request(
            "https://openapi.api.govee.com/router/api/v1/device/" + action,
            data=json.dumps(body).encode(),
            headers={"Govee-API-Key": self.key, "Content-Type": "application/json"},
        )
        with urlopen(request, timeout=5) as response:
            result = json.load(response)
        if result.get("code") != 200:
            raise GoveeError("Govee rechazó la petición.")
        return result

    def power(self):
        result = self.request("state")
        values = {item["instance"]: item.get("state", {}).get("value")
                  for item in result["payload"]["capabilities"]}
        if values.get("online") is not True:
            raise GoveeError("La bombilla está sin conexión.")
        if values.get("powerSwitch") not in (0, 1):
            raise GoveeError("Govee no indicó el estado de la luz.")
        return int(values["powerSwitch"])

    def toggle(self, cancelled):
        target = 1 - self.power()
        if cancelled.is_set():
            raise GoveeError("Orden cancelada.")
        self.request("control", capability={
            "type": "devices.capabilities.on_off", "instance": "powerSwitch", "value": target,
        })
        # A delayed state update only warrants another read, never a second toggle.
        for delay in (0.9, 2):
            time.sleep(delay)
            if self.power() == target:
                return target
        raise GoveeError("Govee aún no ha confirmado el cambio.")
