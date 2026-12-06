from concurrent.futures import Future
from importlib.util import find_spec
import unittest
from unittest.mock import Mock


@unittest.skipUnless(find_spec("websockets"), "Install the GPT-Live voice requirements")
class LiveButtonTests(unittest.TestCase):
    def test_press_and_release_keeps_session_open_until_new_press(self):
        from modules.conversation.live import LiveButton

        task = Future()
        submit = Mock(return_value=task)
        button = LiveButton(submit)
        button.event(0, True)
        button.event(0, False)
        submit.assert_not_called()
        button.event(1, True)
        button.event(1, True)
        button.event(1, False)
        submit.assert_called_once()
        cancel = submit.call_args.args[0]
        self.assertFalse(cancel.is_set())
        button.event(2, True)
        self.assertTrue(cancel.is_set())
        submit.assert_called_once()

    def test_disconnect_cancels_and_rearms_after_release(self):
        from modules.conversation.live import LiveButton

        task = Future()
        submit = Mock(return_value=task)
        button = LiveButton(submit)
        button.event(0, False)
        button.event(1, True)
        button.disconnect()
        self.assertTrue(submit.call_args.args[0].is_set())
        task.set_result(None)
        button.completed()
        button.event(1, True)
        submit.assert_called_once()
