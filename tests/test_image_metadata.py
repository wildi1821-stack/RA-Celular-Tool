import unittest, tempfile, struct, zipfile
from pathlib import Path
from core.image_metadata import image_metadata

class ImageMetadataTests(unittest.TestCase):
    def inspect(self, data):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'image'; p.write_bytes(data); return image_metadata(p)
    def test_boot(self):
        self.assertEqual(self.inspect(b'ANDROID!'+bytes(32)+struct.pack('<I',4))['header_version'],4)
    def test_sparse(self):
        self.assertEqual(self.inspect(struct.pack('<I4H4I',0xed26ff3a,1,0,28,12,4096,10,1,0))['expanded_bytes'],40960)
    def test_payload(self):
        self.assertFalse(self.inspect(b'CrAU'+struct.pack('>QQ',2,999))['header_plausible'])
    def test_avb(self):
        self.assertFalse(self.inspect(b'AVB0'+bytes(252))['signature_verified'])
    def test_unknown(self):
        self.assertEqual(self.inspect(b'')['format'],'unknown')
    def test_zip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'ota.zip'
            with zipfile.ZipFile(p,'w') as z: z.writestr('payload.bin',b'x')
            self.assertTrue(image_metadata(p)['ota_payload'])
