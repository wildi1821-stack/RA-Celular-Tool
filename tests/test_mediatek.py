import unittest,tempfile,hashlib
from pathlib import Path
from platforms.mediatek.diagnostics import identify,inspect_da,parse_scatter
class MediaTekTests(unittest.TestCase):
    def test_filter(self):
        self.assertEqual(len(identify([{'vid':'0E8D'},{'vid':'05C6'}])),1)
    def test_not_confirmed(self):
        self.assertFalse(identify([{'vid':'0E8D'}])[0]['confirmed'])
    def test_scatter(self):
        r=parse_scatter('platform: MT6765\n- partition_index: SYS0\n  partition_name: boot\n  partition_size: 0x1000')
        self.assertEqual(r['platform'],'MT6765'); self.assertEqual(r['partitions'][0]['partition_size'],4096)
    def test_bad_scatter(self):
        with self.assertRaises(ValueError): parse_scatter('invalid')
    def test_invalid_number(self):
        self.assertTrue(parse_scatter('- partition_index: SYS0\n partition_size: -1')['warnings'])
    def test_da_hash(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.bin'; p.write_bytes(b'abc'); r=inspect_da(p)
            self.assertEqual(r['sha256'],hashlib.sha256(b'abc').hexdigest()); self.assertFalse(r['signature_verified'])
