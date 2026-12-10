import unittest
from unittest.mock import Mock
from core.recovery import reboot
class RecoveryTests(unittest.TestCase):
    def test_normal(self):
        r=Mock(side_effect=[('ABC device\n',''),('','')]); self.assertFalse(reboot('adb','ABC','normal',True,runner=r)['arrival_verified']); r.assert_called_with('adb',['-s','ABC','reboot'])
    def test_recovery(self):
        r=Mock(side_effect=[('ABC device\n',''),('','')]); reboot('adb','ABC','recovery',True,runner=r); r.assert_called_with('adb',['-s','ABC','reboot','recovery'])
    def test_fastboot(self):
        r=Mock(side_effect=[('ABC fastboot\n',''),('','')]); reboot('fastboot','ABC','bootloader',True,runner=r); r.assert_called_with('fastboot',['-s','ABC','reboot-bootloader'])
    def test_no_confirmation(self):
        r=Mock(); self.assertRaises(ValueError,reboot,'adb','ABC','normal',runner=r); r.assert_not_called()
    def test_unauthorized(self):
        r=Mock(return_value=('ABC unauthorized\n','')); self.assertRaises(RuntimeError,reboot,'adb','ABC','normal',True,runner=r); self.assertEqual(r.call_count,1)
    def test_invalid_mode(self):
        r=Mock(); self.assertRaises(ValueError,reboot,'fastboot','ABC','recovery',True,runner=r); r.assert_not_called()
