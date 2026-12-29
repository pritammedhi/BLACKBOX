import sys
import time
import unittest

from sensors import anomalies, changes, crashes, inventory


class Engine(unittest.TestCase):
    def test_warmup(self):
        self.assertEqual(anomalies([{}] * 11, {}), [])

    def test_outlier(self):
        base = dict(cpu=10, ram=40, net=10)
        self.assertEqual(anomalies([base] * 20, base), [])
        result = anomalies(
            [base] * 19 + [dict(base, cpu=100)], dict(base, cpu=90, ram=70, net=None)
        )
        self.assertEqual(len(result), 2)
        self.assertIn("median 10", result[0])

    def test_noisy_baseline(self):
        self.assertFalse(
            anomalies(
                [dict(cpu=x, ram=30, net=None) for x in [10, 90] * 10],
                dict(cpu=95, ram=30, net=100),
            )
        )

    def test_registry_diff(self):
        a = {"Startup": {"A": ""}, "Software": {"tool": "1"}}
        b = {"Startup": {"B": ""}, "Software": {"tool": "2"}}
        self.assertEqual(changes(None, a), [])
        self.assertEqual(changes(a, a), [])
        self.assertEqual(
            changes(a, b),
            [
                "Software changed • tool 1 → 2",
                "Startup removed • A ",
                "Startup added • B ",
            ],
        )

    @unittest.skipUnless(sys.platform == "win32", "Windows APIs")
    def test_native_sources(self):
        self.assertIn("Startup", inventory())
        self.assertIsInstance(crashes(int(time.time()) - 60), list)
