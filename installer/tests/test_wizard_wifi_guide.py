"""The wizard's Wi-Fi guides must fit an 80-column console, timestamps included."""
import ast
import builtins
import contextlib
import io
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'computer'))
from console_output import TimestampedStream  # noqa: E402

tree = ast.parse((ROOT/'computer/wizard.py').read_text())
wanted = {'WIFI_GUIDE', 'SWITCH_GUIDE', 'FIVE_GHZ_HINTS',
          'print_wifi_guide', 'print_switch_guide', 'choose_robot_wifi'}
nodes = [node for node in tree.body
         if (isinstance(node, ast.Assign) and node.targets[0].id in wanted)
         or (isinstance(node, ast.FunctionDef) and node.name in wanted)]
namespace = {}
exec(compile(ast.Module(body=nodes, type_ignores=[]), 'wizard-wifi-guide', 'exec'), namespace)


class WifiGuide(unittest.TestCase):
    network = SimpleNamespace(ssid='Home-5G', host='192.168.1.20', prefix=24)

    def render(self, name, *args, answers=()):
        """Run a wizard function as the console shows it: through TimestampedStream."""
        out = io.StringIO()
        replies = iter(answers)
        with contextlib.redirect_stdout(TimestampedStream(out)), \
                mock.patch.object(builtins, 'input', lambda: next(replies)):
            namespace[name](self.network, *args)
        return out.getvalue()

    def test_guides_are_ascii_and_fit_80_columns_with_timestamps(self):
        for name in ('print_wifi_guide', 'print_switch_guide'):
            text = self.render(name)
            self.assertTrue(text.isascii(), name)
            lines = text.splitlines()
            self.assertTrue(all(line.startswith('[') for line in lines), name)
            widest = max(lines, key=len)
            self.assertLessEqual(len(widest), 80, f'{name}: {widest!r}')

    def test_overview_frames_home_wifi_computer_and_robot(self):
        text = self.render('print_wifi_guide')
        for needle in ("Home Wi-Fi: 'Home-5G'", 'Your computer (192.168.1.20)',
                       'Your robot', 'Robot setup AP', 'Optional setups', 'access-point'):
            self.assertIn(needle, text)

    def test_switch_guide_says_when_and_who(self):
        text = self.render('print_switch_guide')
        self.assertIn('YOU switch here', text)
        self.assertIn('BY ITSELF', text)
        self.assertIn("'Home-5G'", text)

    def test_keeping_computer_ssid_does_not_claim_it_differs(self):
        text = self.render('choose_robot_wifi', answers=('', 'YES'))
        self.assertNotIn('differs', text)
        self.assertIn('suggests 5/6 GHz', text)

    def test_other_ssid_reports_difference_and_subnet(self):
        text = self.render('choose_robot_wifi', answers=('Home-2.4G', 'YES'))
        self.assertIn("'Home-2.4G' differs from the computer SSID 'Home-5G'", text)
        self.assertIn('192.168.1.20/24', text)


if __name__ == '__main__':
    unittest.main()
