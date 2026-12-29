import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import updates


class Updates(unittest.TestCase):
    def test_version_order(self):
        self.assertTrue(updates.newer("v1.10.0"))
        self.assertFalse(updates.newer("v1.0.0"))
        self.assertFalse(updates.newer("v0.99.99"))

    def test_reject_invalid_metadata(self):
        for tag in [None, "v1.1.0-beta", "https://example.invalid", "v2.1.1/other"]:
            with self.assertRaises(ValueError):
                updates.newer(tag)

    def test_opt_in(self):
        with TemporaryDirectory() as d, patch.object(updates, "PREF", Path(d)/"check"):
            self.assertFalse(updates.PREF.exists())
            updates.toggle()
            self.assertTrue(updates.PREF.exists())
            updates.toggle()
            self.assertFalse(updates.PREF.exists())
