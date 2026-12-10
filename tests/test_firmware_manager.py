import unittest
import tempfile
import hashlib
from pathlib import Path
from core.firmware_manager import inspect

class FirmwareTests(unittest.TestCase):
    def test_match(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'AP_test.tar.md5'; p.write_bytes(b'abc')
            r=inspect(p,hashlib.sha256(b'abc').hexdigest(),'SM-A','sm-a')
            self.assertTrue(r['hash_matches']); self.assertTrue(r['model_matches']); self.assertFalse(r['flash_authorized']); self.assertEqual(r['kind'],'Samsung TAR.MD5')
    def test_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.img'; p.write_bytes(b'abc')
            r=inspect(p,'0'*64,'A','B'); self.assertFalse(r['hash_matches']); self.assertFalse(r['model_matches'])
    def test_empty(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.pac'; p.touch(); r=inspect(p); self.assertEqual(r['size'],0); self.assertIsNone(r['hash_matches'])
    def test_invalid(self):
        with self.assertRaises(ValueError): inspect('missing','bad')
    def test_missing(self):
        with self.assertRaises(ValueError): inspect('missing')
