"""The wizard's Wi-Fi guides must stay printable on any console and name all three networks."""
import ast
import contextlib
import io
from pathlib import Path
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]
tree = ast.parse((ROOT/'computer/wizard.py').read_text())
wanted = {'WIFI_GUIDE', 'SWITCH_GUIDE', 'print_wifi_guide', 'print_switch_guide'}
nodes = [node for node in tree.body
         if (isinstance(node, ast.Assign) and node.targets[0].id in wanted)
         or (isinstance(node, ast.FunctionDef) and node.name in wanted)]
namespace = {}
exec(compile(ast.Module(body=nodes, type_ignores=[]), 'wizard-wifi-guide', 'exec'), namespace)


class WifiGuide(unittest.TestCase):
    network = SimpleNamespace(ssid='Home-5G', host='192.168.1.20', prefix=24)

    def render(self, name):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            namespace[name](self.network)
        return out.getvalue()

    def test_ascii_and_80_columns(self):
        for name in ('print_wifi_guide', 'print_switch_guide'):
            text = self.render(name)
            self.assertTrue(text.isascii(), name)
            self.assertLessEqual(max(len(line) for line in text.splitlines()), 80, name)

    def test_overview_names_networks_and_setups(self):
        text = self.render('print_wifi_guide')
        for needle in ('[1] COMPUTER Wi-Fi', '[2] ROBOT Wi-Fi', '[3] ROBOT SETUP AP',
                       "'Home-5G'", '192.168.1.20', ' A) ', ' B) ', ' C) ', 'access-point'):
            self.assertIn(needle, text)

    def test_switch_guide_says_when_and_who(self):
        text = self.render('print_switch_guide')
        self.assertIn('YOU switch here', text)
        self.assertIn('BY ITSELF', text)
        self.assertIn('[1] "Home-5G"', text)


if __name__ == '__main__':
    unittest.main()
