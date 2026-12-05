from threading import Barrier
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from main import run_modules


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
