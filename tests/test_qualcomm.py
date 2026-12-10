import unittest,tempfile,hashlib
from pathlib import Path
from platforms.qualcomm import diagnostics as q
class QualcommTests(unittest.TestCase):
    def test_edl(self): self.assertTrue(q.identify_usb([{'vid':'05C6','pid':'9008'}])[0]['edl_hint'])
    def test_other(self): self.assertEqual(q.identify_usb([{'vid':'0E8D'}]),[])
    def test_cpu(self): self.assertEqual(q.identify_cpu({'soc':'sm8750'})['matches'],['SM8750'])
    def test_conflict(self): self.assertEqual(q.identify_cpu({'soc':'SM8750','platform':'MT6765'})['status'],'conflict')
    def test_hash(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'sample.bin'; p.write_bytes(b'\x7fELFsample'); self.assertTrue(q.inspect_firehose(p,hashlib.sha256(p.read_bytes()).hexdigest())['hash_matches'])
    def test_xml(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'sample.xml'; p.write_text('<data><program label="system"/></data>'); self.assertEqual(q.inspect_xml(p,'program')['count'],1)
    def test_patch(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'sample.xml'; p.write_text('<patches><patch filename="DISK"/></patches>'); self.assertEqual(q.inspect_xml(p,'patch')['count'],1)
    def test_dtd(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'sample.xml'; p.write_text('<!DOCTYPE data><data/>'); self.assertRaises(ValueError,q.inspect_xml,p,'program')
