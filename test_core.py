# Created and owned by Shoukhin.
import unittest,json,tempfile
from pathlib import Path
from core import run
E=json.loads(Path(__file__).with_name("example.json").read_text())
def o(t,h=False,s="demo"):return dict(service=s,at=t,healthy=h)
class Tests(unittest.TestCase):
    def test_threshold(self):self.assertEqual(len(run(E)["recommendations"]),1)
    def test_cooldown(self):self.assertEqual(len(run(dict(E,observations=[o(10),o(20),o(30)]))["recommendations"]),1)
    def test_again(self):self.assertEqual(len(run(dict(E,observations=[o(10),o(20),o(80)]))["recommendations"]),2)
    def test_recovery(self):self.assertEqual(run(dict(E,observations=[o(10),o(20,True),o(30)]))["state"][0]["failures"],1)
    def test_separate(self):self.assertEqual(len(run(dict(E,observations=[o(10),o(20,s="other")]))["recommendations"]),0)
    def test_stale(self):
        with self.assertRaises(ValueError):run(dict(E,observations=[o(10),o(10)]))
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/"state.sqlite");run(dict(E,observations=[o(10)]),db);self.assertEqual(len(run(dict(E,observations=[o(20)]),db)["recommendations"]),1)
    def test_invalid(self):
        with self.assertRaises(ValueError):run(dict(E,threshold=0))
