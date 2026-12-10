import unittest
import tempfile
import hashlib
from pathlib import Path
from platforms.amlogic import diagnostics as d
class TestAmlogic(unittest.TestCase):
    def test_usb(self): self.assertEqual(len(d.identify_usb([{'vid':'1B8E'},{'vid':'05C6'}])),1)
    def test_mode(self):
        r=d.identify_usb([{'vid':'1B8E','pid':'C003'}])[0]; self.assertEqual(r['mode_hint'],'Possible USB Burning'); self.assertFalse(r['mode_confirmed'])
    def test_cpu(self): self.assertEqual(d.identify_cpu({'soc':'s905x4'})['matches'],['S905X4'])
    def test_conflict(self): self.assertEqual(d.identify_cpu({'soc':'S912','platform':'MT6765'})['status'],'conflict')
    def test_unknown(self): self.assertEqual(d.identify_cpu({'soc':'S9999'})['status'],'unknown')
    def test_hash(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'sample.img'; p.write_bytes(b'example'); h=hashlib.sha256(b'example').hexdigest(); r=d.inspect_file(p,'img',h); self.assertTrue(r['hash_matches']); self.assertFalse(r['format_verified'])
    def test_empty(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'fdl.bin'; p.touch(); self.assertTrue(d.inspect_file(p,'img')['empty'])
    def test_bad_hash(self):
        with self.assertRaises(ValueError): d.inspect_file('unused','img','bad')
