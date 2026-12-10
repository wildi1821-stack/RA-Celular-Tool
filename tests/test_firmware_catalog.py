import unittest,tempfile
from pathlib import Path
from core.firmware_catalog import inventory

class CatalogTests(unittest.TestCase):
    def test_inventory(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); (p/'a.img').write_bytes(b'abc'); (p/'skip.exe').write_bytes(b'x'); (p/'sub').mkdir()
            r=inventory(p); self.assertEqual(len(r['files']),1); self.assertFalse(r['files'][0]['flash_authorized']); self.assertFalse(r['truncated'])
    def test_limit(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); (p/'a.img').touch(); (p/'b.img').touch(); self.assertTrue(inventory(p,1)['truncated'])
    def test_invalid(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): inventory(d,0)
