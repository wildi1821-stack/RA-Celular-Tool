import unittest, tempfile, sys
from pathlib import Path
from unittest.mock import patch
from core import platform_tools


class PlatformToolsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.exe = 'adb.exe' if sys.platform == 'win32' else 'adb'

    def test_selected_folder_priority(self):
        (self.dir / self.exe).write_bytes(b'')
        self.assertEqual(platform_tools.resolve('adb', self.dir), str(self.dir / self.exe))

    def test_selected_missing_file_falls_through(self):
        # Carpeta elegida sin el binario: no la usa, cae a PATH (nombre pelado).
        with patch.object(platform_tools, 'bundled_dir', return_value=None):
            self.assertEqual(platform_tools.resolve('adb', self.dir), 'adb')

    def test_bundled_fallback(self):
        (self.dir / self.exe).write_bytes(b'')
        with patch.object(platform_tools, 'bundled_dir', return_value=self.dir):
            self.assertEqual(platform_tools.resolve('adb'), str(self.dir / self.exe))

    def test_path_fallback(self):
        with patch.object(platform_tools, 'bundled_dir', return_value=None):
            self.assertEqual(platform_tools.resolve('fastboot'), 'fastboot')

    def test_paths_pair(self):
        with patch.object(platform_tools, 'bundled_dir', return_value=None):
            self.assertEqual(platform_tools.paths(), ('adb', 'fastboot'))


if __name__ == '__main__':
    unittest.main()
