import tempfile, unittest, struct, zlib
from pathlib import Path
from core.firmware_layout import inspect_gpt, inspect_sparse
from core.firmware_manager import inspect

class LayoutTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.p=Path(self.tmp.name)/'test.img'
    def sparse(self):
        return struct.pack('<I4H4I',0xed26ff3a,1,0,28,12,4096,2,1,0)+struct.pack('<2H2I',0xcac3,0,2,12)
    def test_sparse(self):
        self.p.write_bytes(self.sparse()); self.assertTrue(inspect(self.p)['image_metadata']['layout']['valid'])
    def test_sparse_truncated(self):
        self.p.write_bytes(self.sparse()[:-1]); self.assertFalse(inspect_sparse(self.p)['valid'])
    def test_sparse_trailing(self):
        self.p.write_bytes(self.sparse()+b'x'); self.assertFalse(inspect_sparse(self.p)['valid'])
    def gpt(self):
        b=bytearray(4096); e=bytearray(128); e[0]=1; struct.pack_into('<QQ',e,32,3,4); e[56:58]=b'A\0'; b[1024:1152]=e
        h=bytearray(92); h[:8]=b'EFI PART'; struct.pack_into('<II',h,8,0x10000,92); struct.pack_into('<QIII',h,72,2,1,128,zlib.crc32(e)); struct.pack_into('<I',h,16,zlib.crc32(h)); b[512:604]=h; return b
    def test_gpt(self):
        self.p.write_bytes(self.gpt()); r=inspect_gpt(self.p); self.assertTrue(r['header_crc_valid']); self.assertTrue(r['entries_crc_valid']); self.assertEqual(r['partitions'][0]['name'],'A')
    def test_gpt_bad_crc(self):
        b=self.gpt(); b[1024]^=1; self.p.write_bytes(b); self.assertFalse(inspect_gpt(self.p)['entries_crc_valid'])
    def test_unknown(self):
        self.p.write_bytes(b'abc'); self.assertIsNone(inspect_gpt(self.p))
