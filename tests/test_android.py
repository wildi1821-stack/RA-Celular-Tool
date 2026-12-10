import unittest
from core.android_detector import scan,parse_devices,parse_var
class AndroidTests(unittest.TestCase):
    def test_adb_list(self): self.assertEqual(parse_devices('List of devices attached\nABC device product:x\nDEF unauthorized')[1]['state'],'unauthorized')
    def test_fastboot_var(self): self.assertEqual(parse_var('(bootloader) product: test\nFinished','product'),'test')
    def test_missing_var(self): self.assertIsNone(parse_var('Finished','product'))
    def test_scan(self):
        def fake(tool,args):
            if args[0]=='devices': return ('ABC device\nDEF unauthorized' if tool=='adb' else 'XYZ fastboot','')
            self.assertNotIn('DEF',args)
            return ('value\n','') if tool=='adb' else ('',args[-1]+': value')
        r=scan(runner=fake); self.assertEqual(len(r['devices']),3); self.assertEqual(r['devices'][0]['info']['model'],'value'); self.assertEqual(r['devices'][1]['info'],{}); self.assertEqual(r['devices'][2]['info']['product'],'value')
    def test_missing_tool(self):
        def fake(tool,args): raise FileNotFoundError(tool)
        self.assertEqual(len(scan(runner=fake)['errors']),2)
