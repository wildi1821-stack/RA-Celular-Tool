import hashlib
import tempfile
import unittest
from pathlib import Path
from core.flash_plan import plan

class FlashPlanTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)/'firmware.zip'; self.path.write_bytes(b'fixture')
        self.args = dict(path=self.path, expected_sha256=hashlib.sha256(b'fixture').hexdigest(), serial='A', device_model='Model A', firmware_model='Model A', devices=[{'serial':'A','transport':'adb','state':'device','info':{'model':'Model A'}}], confirmed=True)
    def check(self, **kwargs): return plan(**(self.args | kwargs))
    def test_valid_preliminary(self): self.assertTrue(self.check()['preliminary_ok']); self.assertFalse(self.check()['write_allowed'])
    def test_hash(self): self.assertFalse(self.check(expected_sha256='0'*64)['preliminary_ok'])
    def test_model(self): self.assertFalse(self.check(firmware_model='B')['preliminary_ok'])
    def test_missing_device(self): self.assertFalse(self.check(devices=[])['preliminary_ok'])
    def test_duplicate(self): self.assertFalse(self.check(devices=self.args['devices']*2)['preliminary_ok'])
    def test_confirmation(self): self.assertFalse(self.check(confirmed=False)['preliminary_ok'])
    def test_empty(self): self.path.write_bytes(b''); self.assertFalse(self.check()['preliminary_ok'])
    def test_unauthorized(self): self.args['devices'][0]['state']='unauthorized'; self.assertFalse(self.check()['preliminary_ok'])
