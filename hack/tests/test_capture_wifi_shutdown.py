import contextlib
import importlib.util
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch, MagicMock

spec = importlib.util.spec_from_file_location(
    "capture", Path(__file__).resolve().parents[1] / "capture_wifi_shutdown.py")
capture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(capture)


class CaptureTests(unittest.TestCase):
    def setUp(self):
        self.values = dict(thing_name="synthetic/device", region="test-region",
                           App_Type="test-app", token="SYNTHETIC-SECRET")
        config_patch = patch.object(capture, "CONFIG", self.values)
        config_patch.start()
        self.addCleanup(config_patch.stop)

    def run_capture(self, reply, extra=()):
        output = io.StringIO()
        sock = MagicMock()
        sock.recv.return_value = reply
        with patch.object(capture, "connect") as connect, patch(
            "sys.argv", ["capture", *extra]
        ), contextlib.redirect_stdout(output):
            connect.return_value.__enter__.return_value = sock
            result = capture.main()
        return result, output.getvalue(), connect, sock

    def test_request_and_both_encodings(self):
        for encoded in (False, True):
            data = dict(Notify_Info="upload_log", CMD=capture.EXPECTED_CMD)
            reply = json.dumps(dict(packet_type="general_2_device",
                                    data=json.dumps(data) if encoded else data))
            result, output, connect, sock = self.run_capture(reply)
            self.assertEqual(result, 0)
            self.assertIn("Contains exact Wi-Fi deletion command: True", output)
            self.assertIn("Upload-log notification: True", output)
            self.assertNotIn(capture.EXPECTED_CMD, output)
            self.assertNotIn(self.values["token"], output)
            self.assertNotIn(self.values["thing_name"], output)
            self.assertEqual(connect.call_args.args,
                             ("wss://zigma.iot.grit-cloud.com/synthetic%2Fdevice",))
            opts = connect.call_args.kwargs
            self.assertEqual(opts["additional_headers"]["token"], self.values["token"])
            self.assertNotIn("ssl", opts)
            self.assertEqual(opts["max_size"], 1024 * 1024)
            sock.send.assert_called_once()
            self.assertEqual(json.loads(sock.send.call_args.args[0]),
                             dict(version="1.0", region="test-region",
                                  packet_type="update_shadow", data={}))
            sock.recv.assert_called_once_with(timeout=18.0)

    def test_binary_nonmatching_reply(self):
        result, output, _, _ = self.run_capture(b'{"data":{"CMD":"echo test"}}')
        self.assertEqual(result, 0)
        self.assertIn("Contains exact Wi-Fi deletion command: False", output)
        self.assertIn("Identical to robot capture: False", output)
        self.assertNotIn("echo test", output)

    def test_malformed_reply(self):
        for frame in ('not json', '[]', '{"data":"not json"}'):
            with self.assertRaises(ValueError):
                self.run_capture(frame)

    def test_invalid_config_never_connects(self):
        for value in ({}, [], dict(self.values, token="")):
            with patch.object(capture, "CONFIG", value), patch.object(capture, "connect") as connect, patch(
                "sys.argv", ["capture"]
            ), self.assertRaises(ValueError):
                capture.main()
            connect.assert_not_called()

    def test_invalid_timeout_never_connects(self):
        for timeout in ('0', '-1', 'nan', 'inf', '301'):
            with patch.object(capture, "connect") as connect, patch(
                "sys.argv", ["capture", "--timeout", timeout]
            ), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as exc:
                capture.main()
            self.assertEqual(exc.exception.code, 2)
            connect.assert_not_called()

    def test_config_option_removed(self):
        with patch.object(capture, "connect") as connect, patch(
            "sys.argv", ["capture", "--config", "unused.json"]
        ), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as exc:
            capture.main()
        self.assertEqual(exc.exception.code, 2)
        connect.assert_not_called()


if __name__ == "__main__":
    unittest.main()
