from pathlib import Path
import tempfile
from threading import Event
import unittest
from unittest.mock import Mock, patch
import asyncio
import json

from modules.sensors.claps import ClapDetector
from modules.sensors.govee import Bulb, GoveeError
from modules.sensors.service import Automation


def sequence(pulses, missing=()):
    detector = ClapDetector()
    events = []
    for now in range(0, 4001, 50):
        if now in missing:
            continue
        loud = any(start <= now < start + duration for start, duration in pulses)
        if detector.feed(now, loud):
            events.append(now)
        assert not detector.feed(now, loud)
    return events


class ClapTests(unittest.TestCase):
    def test_valid_pairs_and_boundaries(self):
        for delay in (500, 850, 1500):
            self.assertEqual(len(sequence([(400, 100), (400 + delay, 100)])), 1)

    def test_ignore_unpaired_or_sustained_noise(self):
        for pulses in ([(400, 50)], [(400, 50), (800, 50)], [(400, 50), (1950, 50)],
                       [(400, 500), (1400, 50)], [(400, 50), (1200, 500)]):
            self.assertFalse(sequence(pulses))

    def test_stale_gap(self):
        self.assertFalse(sequence([(400, 50), (1400, 50)], range(850, 1100, 50)))

    def test_preferences_and_browser_migration(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            app = Automation(directory)
            self.assertFalse(app.enabled)
            app.change({"initial": 7400})
            app.change({"initial": 5000})
            self.assertEqual(app.threshold, 7400)
            with self.assertRaises(ValueError):
                app.change({"threshold": 0})
            with self.assertRaises(ValueError):
                app.change({"enabled": True})
            app.change({"threshold": 6200})
            self.assertEqual(Automation(directory).threshold, 6200)


class GoveeTests(unittest.TestCase):
    @patch("modules.sensors.govee.time.sleep")
    def test_one_command_even_when_confirmation_lags(self, sleep):
        bulb = Bulb("dummy", "fixture")
        bulb.power = Mock(side_effect=[0, 0, 1])
        bulb.request = Mock()
        self.assertEqual(bulb.toggle(Event()), 1)
        bulb.request.assert_called_once_with("control", capability={
            "type": "devices.capabilities.on_off", "instance": "powerSwitch", "value": 1,
        })

    def test_ignore_offline_state(self):
        bulb = Bulb("dummy", "fixture")
        bulb.request = Mock(return_value={"payload": {"capabilities": [
            {"instance": "online", "state": {"value": False}},
            {"instance": "powerSwitch", "state": {"value": 1}},
        ]}})
        with self.assertRaises(GoveeError):
            bulb.toggle(Event())
        bulb.request.assert_called_once_with("state")


class ManualLightTests(unittest.IsolatedAsyncioTestCase):
    async def test_manual_toggle_without_sensor_and_reject_concurrent_request(self):
        with tempfile.TemporaryDirectory() as tmp:
            app = Automation(Path(tmp))
            app.bulb = Mock()
            app.bulb.toggle.return_value = 1
            reader = asyncio.StreamReader()
            reader.feed_data(b'{"toggle":true}\n')
            reader.feed_eof()
            writer = Mock()
            writer.drain = unittest.mock.AsyncMock()
            await app.serve(reader, writer)
            reply = json.loads(writer.write.call_args.args[0])
            self.assertTrue(reply['busy'])
            self.assertFalse(reply['live'])
            await app.job
            self.assertEqual(app.power, 1)
            self.assertEqual(app.message, 'Encendido confirmado')
            app.bulb.toggle.assert_called_once()
            app.busy = True
            reader = asyncio.StreamReader()
            reader.feed_data(b'{"toggle":true}\n')
            reader.feed_eof()
            await app.serve(reader, writer)
            self.assertIn('error', json.loads(writer.write.call_args.args[0]))
