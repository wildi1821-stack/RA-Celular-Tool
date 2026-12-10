import unittest, tempfile
from pathlib import Path
from core.backup import backup, restore
class BackupTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.root=Path(self.tmp.name)/'backup'; self.calls=[]
    def runner(self,tool,args):
        self.calls.append(args)
        if args[0]=='devices': return 'List of devices attached\nabc device\n',''
        if 'pull' in args:
            p=Path(args[-1]); p.mkdir(); (p/'photo.jpg').write_bytes(b'photo')
        return '', ''
    def make(self): return backup('abc','DCIM',self.root,True,runner=self.runner)
    def test_backup(self): self.assertEqual(len(self.make()['files']),1)
    def test_confirmation(self):
        with self.assertRaises(ValueError): backup('abc','DCIM',self.root,runner=self.runner)
    def test_folder(self):
        with self.assertRaises(ValueError): backup('abc','../data',self.root,True,runner=self.runner)
    def test_restore(self):
        self.make(); self.assertIn('/sdcard/Download/RA_restore_',restore('abc',self.root,True,runner=self.runner)['destination'])
    def test_tamper(self):
        self.make(); (self.root/'files'/'photo.jpg').write_bytes(b'bad')
        with self.assertRaises(ValueError): restore('abc',self.root,True,runner=self.runner)
    def test_existing(self):
        self.make()
        with self.assertRaises(FileExistsError): self.make()
