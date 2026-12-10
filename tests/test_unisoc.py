import unittest
import tempfile
import hashlib
from pathlib import Path
from platforms.unisoc import diagnostics as d
class TestUnisoc(unittest.TestCase):
    def test_usb(self): self.assertEqual(len(d.identify_usb([{'vid':'1782'},{'vid':'05C6'}])),1)
    def test_mode(self): self.assertFalse(d.identify_usb([{'vid':'1782'}])[0]['mode_confirmed'])
    def test_cpu(self): self.assertEqual(d.identify_cpu({'soc':'t606'})['matches'],['T606'])
    def test_conflict(self): self.assertEqual(d.identify_cpu({'soc':'T612','platform':'MT6765'})['status'],'conflict')
    def test_unknown(self): self.assertEqual(d.identify_cpu({'soc':'T9999'})['status'],'unknown')
    def test_hash(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'sample.pac'; p.write_bytes(b'example'); h=hashlib.sha256(b'example').hexdigest(); r=d.inspect_file(p,'pac',h); self.assertTrue(r['hash_matches']); self.assertFalse(r['format_verified'])
    def test_empty(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'fdl.bin'; p.touch(); self.assertTrue(d.inspect_file(p,'fdl1')['empty'])
    def test_bad_hash(self):
        with self.assertRaises(ValueError): d.inspect_file('unused','fdl2','bad')
