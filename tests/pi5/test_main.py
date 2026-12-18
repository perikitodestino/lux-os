import io
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from threading import Barrier
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from main import control_conversation, main, run_modules
from modules.conversation.preference import read_mode, read_preference, write_mode, write_preference


class ModuleTests(unittest.TestCase):
    def test_selected_modules_run_together_and_share_the_stop_event(self):
        barrier = Barrier(2, timeout=5)
        reached = []
        config = {"playback": {"volume": 0.6}}

        def first(settings, shared, stop):
            reached.append((settings["entrypoint"], shared))
            barrier.wait()
            stop.set()

        def second(settings, shared, stop):
            reached.append((settings["entrypoint"], shared))
            barrier.wait()
            self.assertTrue(stop.wait(5))

        entries = {
            "conversation": {"entrypoint": "modules.conversation.service:run"},
            "web": {"entrypoint": "modules.web.server:run"},
        }
        with patch("main.signal.signal"), patch("main.importlib.import_module", side_effect=[
            SimpleNamespace(run=first), SimpleNamespace(run=second)
        ]):
            run_modules(entries, config)
        self.assertCountEqual(reached, [(value["entrypoint"], config) for value in entries.values()])


class ConversationPreferenceTests(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(TemporaryDirectory())
        self.config = Path(folder) / "config.toml"
        self.config.write_text(
            '[modules.conversation]\nentrypoint = "modules.conversation.service:run"\n',
            encoding="utf-8",
        )

    def launch(self, *args):
        with patch("sys.argv", ["main.py", "--config", str(self.config), *args]):
            main()

    def test_persistent_off_blocks_boot_and_an_explicit_voice_start(self):
        write_preference(self.config, False)
        with patch("main.run_modules") as run:
            self.launch()
            with self.assertRaises(SystemExit) as check:
                self.launch("--conversation", "check")
            self.assertEqual(check.exception.code, 1)
            with self.assertRaises(SystemExit) as start:
                self.launch("--module", "conversation")
            self.assertEqual(start.exception.code, 2)
        run.assert_not_called()

    def test_missing_preference_defaults_off(self):
        with self.assertRaises(SystemExit) as check:
            self.launch("--conversation", "check")
        self.assertEqual(check.exception.code, 1)

    def test_core_leaves_voice_to_its_own_service(self):
        write_preference(self.config, True)
        with patch("main.run_modules") as run:
            self.launch("--exclude-module", "conversation")
            run.assert_not_called()
            self.launch("--module", "conversation")
            self.assertEqual(set(run.call_args.args[0]), {"conversation"})

    def test_explicit_voice_launch_uses_the_selected_live_entrypoint(self):
        write_preference(self.config, True)
        write_mode(self.config, "live")
        with patch("main.run_modules") as run:
            self.launch("--module", "conversation")
            self.assertEqual(run.call_args.args[0]["conversation"]["entrypoint"], "modules.conversation.live:run")

    @unittest.skipUnless(os.name == "posix", "systemd control runs on the Pi")
    def test_voice_changes_use_only_the_voice_service_and_save_before_stopping(self):
        with patch("main.subprocess.run") as systemctl, patch("sys.stdout", new_callable=io.StringIO):
            control_conversation(self.config, {}, "on")
            self.assertTrue(read_preference(self.config))
            self.assertEqual(systemctl.call_args.args[0], ["systemctl", "--user", "start", "lux-voice.service"])

            systemctl.side_effect = subprocess.CalledProcessError(1, "systemctl")
            with self.assertRaises(subprocess.CalledProcessError):
                control_conversation(self.config, {}, "off")
            self.assertFalse(read_preference(self.config))
            self.assertEqual(systemctl.call_args.args[0], ["systemctl", "--user", "stop", "lux-voice.service"])

    @unittest.skipUnless(os.name == "posix", "systemd control runs on the Pi")
    def test_changing_mode_while_off_leaves_voice_off(self):
        write_preference(self.config, False)
        with patch("main.subprocess.run") as systemctl, patch("sys.stdout", new_callable=io.StringIO):
            control_conversation(self.config, {}, "live")
            self.assertEqual(read_mode(self.config), "live")
            self.assertFalse(read_preference(self.config))
            systemctl.assert_not_called()
