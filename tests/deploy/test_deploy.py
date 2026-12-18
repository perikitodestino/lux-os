from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "deploy/pi5"))
import deploy
import layout
from migrate_legacy import convert


class Deployment(unittest.TestCase):
    def test_selective_restart(self):
        for path, target in (("pi5/modules/sensors/claps.py", "lux-os"), ("web/main.js", "lux-web"),
                             ("tools/pico/link.py", "lux-drive"), ("pi5/modules/conversation/live.py", "lux-voice")):
            self.assertEqual(deploy.affected({}, {path:"abc"}), {target})
            self.assertEqual(deploy.affected({path:"abc"}, {}), {target})
        self.assertEqual(deploy.affected({}, {"pi5/modules/paths.py":"abc"}), set(layout.UNITS))

    def test_legacy_config(self):
        import tomllib
        old = ('[modules.conversation]\nenabled=true\npico_port="/dev/serial/by-id/robot"\n'
               'whisper_threads=4\n[playback]\nvoice="a"\nlive_volume=0.75\n')
        new = tomllib.loads(convert(old))
        self.assertEqual(new["movement"]["port"], "/dev/serial/by-id/robot")
        self.assertEqual(new["modules"]["conversation"], {"whisper_threads":4})
        self.assertEqual(new["playback"], {"live_volume":0.75})
        with self.assertRaises(RuntimeError):
            convert(old + "[movement]\nport='a'\n")

    def test_failure_after_switch_restores_previous_software_only(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        calls = []
        states = {name:(name != "lux-voice", "enabled") for name in layout.UNITS}
        prefs = {"enabled":False}
        for name, result in dict(current="old", installed=[], release=root, runtime=None, data=prefs,
                                 preferences=prefs, services=states, idle=None, snapshot=None, systemctl=None).items():
            self.enterContext(patch.object(deploy, name, return_value=result))
        self.enterContext(patch("builtins.print"))
        self.enterContext(patch.object(deploy, "ROOT", root))
        self.enterContext(patch.object(deploy, "switch", side_effect=calls.append))
        self.enterContext(patch.object(deploy, "check_release", side_effect=[
            {"files":{}}, {"files":{"pi5/main.py":"123"}}]))
        health = self.enterContext(patch.object(deploy, "health", side_effect=[RuntimeError("test failed"), None]))
        with self.assertRaisesRegex(RuntimeError, "test failed"):
            deploy.activate("new")
        self.assertEqual(calls, ["new", "old"])
        self.assertEqual(health.call_count, 2)
        for call in deploy.systemctl.call_args_list:
            self.assertNotIn("lux-voice", call.args)
        self.assertFalse(any(root.iterdir()))
