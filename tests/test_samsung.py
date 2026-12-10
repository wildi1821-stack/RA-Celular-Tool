import unittest, tempfile, tarfile, io, hashlib
from pathlib import Path
from platforms.samsung.diagnostics import identify_usb, identify_device, firmware_kind, inspect_archive
class SamsungTests(unittest.TestCase):
    def test_usb(self): self.assertFalse(identify_usb([{'vid':'04e8','pid':'685d'}])[0]['mode_confirmed'])
    def test_other_usb(self): self.assertEqual(identify_usb([{'vid':'05c6'}]),[])
    def test_model(self): self.assertEqual(identify_device({'brand':'Samsung','model':'SM-A546E'})['reported_model'],'SM-A546E')
    def test_cpu(self): self.assertEqual(identify_device({'soc':'Exynos 1380'})['exynos_matches'],['EXYNOS1380'])
    def test_conflict(self): self.assertEqual(identify_device({'soc':'EXYNOS1380','platform':'SM8550'})['status'],'conflict')
    def test_kind(self): self.assertEqual([firmware_kind(x+'_test.tar.md5') for x in ('HOME_CSC','CSC','AP','BL','CP')],['HOME_CSC','CSC','AP','BL','CP'])
    def test_tar_md5(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'AP_test.tar.md5'
            with tarfile.open(p,'w') as t:
                i=tarfile.TarInfo('boot.img'); i.size=3; t.addfile(i,io.BytesIO(b'abc'))
            data=p.read_bytes(); p.write_bytes(data+hashlib.md5(data).hexdigest().encode()+b'  AP_test.tar\n')
            r=inspect_archive(p,hashlib.sha256(p.read_bytes()).hexdigest()); self.assertTrue(r['md5_matches']); self.assertTrue(r['sha256_matches']); self.assertEqual(r['entries'][0]['name'],'boot.img')
    def test_invalid(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'bad.tar'; p.write_bytes(b'bad'); self.assertIsNotNone(inspect_archive(p)['tar_error'])
