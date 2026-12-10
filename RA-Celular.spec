# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path
root = Path(SPECPATH)
pt = root/'vendor'/'platform-tools'
pt_datas = [(str(pt/'*'), 'platform-tools')] if pt.is_dir() and any(f.is_file() for f in pt.iterdir()) else []
a = Analysis([str(root/'main.py')], pathex=[str(root)], binaries=[], datas=[(str(root/'database'/'*.json'), 'database'), *pt_datas], hiddenimports=[], hookspath=[], runtime_hooks=[], excludes=[])
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='RA Celular', debug=False, strip=False, upx=False, console=False)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='RA Celular')
