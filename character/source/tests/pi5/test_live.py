from concurrent.futures import Future
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
import unittest
from unittest.mock import AsyncMock, MagicMock, Mock, call, patch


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


@unittest.skipUnless(find_spec("websockets"), "Install the GPT-Live voice requirements")
class LivePlaybackTests(unittest.IsolatedAsyncioTestCase):
    async def test_live_volume_does_not_change_piper_notices(self):
        from modules.conversation import live

        with TemporaryDirectory() as temp:
            config = Path(temp)
            (config / "openai.key").write_text("unused test key", encoding="utf-8")
            notices = [config / "on.wav", config / "off.wav"]
            peer = MagicMock()
            with (
                patch.object(live, "CONFIG", config),
                patch.object(live, "connection", return_value=peer),
                patch.object(live, "start_session", new_callable=AsyncMock),
                patch.object(live, "play_notice", new_callable=AsyncMock) as announce,
                patch.object(live, "stream_audio", new_callable=AsyncMock, return_value=True) as stream,
            ):
                listening = Event()
                await live.button_session({}, notices, {"volume": 0.60, "live_volume": 0.75}, Event(), Event(), listening)
                stream.assert_awaited_once_with(peer.__aenter__.return_value, 0.75, listening)
                self.assertEqual(announce.await_args_list, [call(notices[0], 0.60), call(notices[1], 0.60)])
