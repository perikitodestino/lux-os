import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from modules.movement.read_drive import configured_port


class MovementPort(unittest.TestCase):
    def test_only_paired_port(self):
        with tempfile.TemporaryDirectory() as home, patch("modules.movement.read_drive.CONFIG", Path(home) / "config"):
            path = Path(home) / "config/config.toml"
            path.parent.mkdir(parents=True)
            for value in ("", '[movement]\nport="/dev/ttyACM0"'):
                path.write_text(value)
                with self.assertRaises(ValueError):
                    configured_port()
            port = "/dev/serial/by-id/robot"
            path.write_text(f'[modules.conversation]\npico_port="{port}"')
            with self.assertRaises(ValueError):
                configured_port()
            path.write_text(path.read_text() + f'\n[movement]\nport="{port}2"')
            self.assertEqual(configured_port(), port + "2")
