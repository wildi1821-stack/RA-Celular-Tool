"""Read-only Rockchip inventory. No loader execution or firmware extraction."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from core.processor_detector import CATALOG


def identify_usb(devices):
    return [dict(d, platform_hint='Rockchip', mode_hint=('Possible MaskROM' if 'maskrom' in str(d.get('name','')).lower() else 'Possible Loader' if 'loader' in str(d.get('name','')).lower() else 'Unknown'), mode_confirmed=False)
            for d in devices if str(d.get('vid','')).upper() == '2207']


def identify_cpu(info):
    codes = {str(info.get(k) or '').strip().upper() for k in ('soc','platform')} - {''}
    matches = sorted(c for c in codes if CATALOG.get(c) == 'Rockchip')
    conflict = bool(matches and any(CATALOG.get(c) not in (None,'Rockchip') for c in codes))
    return {'matches':matches, 'families':sorted({re.match(r'[A-Z]+',c).group() for c in matches}),
            'status':'conflict' if conflict else 'catalog_match' if matches else 'unknown',
            'exact_chip_confirmed':False}


def inspect_file(path, kind, expected=None):
    if kind not in ('img','loader'): raise ValueError('Unsupported kind')
    if expected is not None and not re.fullmatch(r'[0-9a-fA-F]{64}',expected):
        raise ValueError('Invalid SHA-256')
    path=Path(path); digest=hashlib.sha256(); size=0
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):
            digest.update(chunk); size+=len(chunk)
    value=digest.hexdigest()
    return {'name':path.name,'declared_kind':kind,'size':size,'sha256':value,
            'hash_matches':None if expected is None else value==expected.lower(),
            'empty':size==0,'format_verified':False,'signature_verified':False,'compatibility':'unknown'}


def main():
    p=argparse.ArgumentParser(); p.add_argument('kind',choices=['img','loader']); p.add_argument('path'); p.add_argument('--expected-sha256'); a=p.parse_args()
    print(json.dumps(inspect_file(a.path,a.kind,a.expected_sha256),indent=2))
if __name__=='__main__': main()
