import tempfile
import unittest
import zipfile
from pathlib import Path
from core.image_metadata import image_metadata
from core.archive_audit import audit_zip

class ArchiveTests(unittest.TestCase):
    def test_paths(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.zip'
            with zipfile.ZipFile(p,'w') as z:
                for name in ['../escape','C:/bad','A.img','a.img']:
                    z.writestr(name,b'x')
            self.assertEqual(audit_zip(p)['issues'],['duplicate_path','unsafe_path'])
    def test_normal(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.zip'
            with zipfile.ZipFile(p,'w') as z: z.writestr('payload.bin',b'abc')
            m=image_metadata(p)
            self.assertTrue(m['ota_payload'])
            self.assertEqual(m['archive_audit']['uncompressed_bytes'],3)
            self.assertFalse(m['archive_audit']['extraction_authorized'])
    def test_rockchip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.img'
            for magic in (b'RKFW',b'RKAF'):
                p.write_bytes(magic+b'\0'*100)
                self.assertEqual(image_metadata(p)['format'],'Rockchip '+magic.decode())
                self.assertFalse(image_metadata(p)['signature_verified'])
