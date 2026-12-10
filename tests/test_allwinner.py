import unittest
import tempfile
import hashlib
from pathlib import Path
from platforms.allwinner import diagnostics as d
class TestAllwinner(unittest.TestCase):
    def test_usb(self): self.assertEqual(len(d.identify_usb([{'vid':'1F3A'},{'vid':'05C6'}])),1)
    def test_mode(self):
        r=d.identify_usb([{'vid':'1F3A','pid':'EFE8'}])[0]; self.assertEqual(r['mode_hint'],'Possible FEL'); self.assertFalse(r['mode_confirmed'])
    def test_cpu(self): self.assertEqual(d.identify_cpu({'soc':'h616'})['matches'],['H616'])
    def test_conflict(self): self.assertEqual(d.identify_cpu({'soc':'H3','platform':'MT6765'})['status'],'conflict')
    def test_unknown(self): self.assertEqual(d.identify_cpu({'soc':'H9999'})['status'],'unknown')
    def test_hash(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'sample.img'; p.write_bytes(b'example'); h=hashlib.sha256(b'example').hexdigest(); r=d.inspect_file(p,'img',h); self.assertTrue(r['hash_matches']); self.assertFalse(r['format_verified'])
    def test_empty(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'fdl.bin'; p.touch(); self.assertTrue(d.inspect_file(p,'img')['empty'])
    def test_bad_hash(self):
        with self.assertRaises(ValueError): d.inspect_file('unused','img','bad')
