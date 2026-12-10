"""Offline Samsung diagnostics; no extraction, flashing or device writes."""
import argparse
import hashlib
import json
import re
import tarfile
from pathlib import Path
from core.processor_detector import CATALOG


def identify_usb(devices):
    return [dict(d, platform_hint='Samsung', mode_hint='Posible Download Mode' if str(d.get('pid','')).upper()=='685D' else 'No confirmado', mode_confirmed=False) for d in devices if str(d.get('vid','')).upper()=='04E8']


def identify_device(info):
    samsung=any(str(info.get(k) or '').strip().lower()=='samsung' for k in ('brand','manufacturer'))
    codes={str(info.get(k) or '').strip().upper().replace(' ','') for k in ('soc','platform')}
    matches=sorted(c for c in codes if CATALOG.get(c)=='Samsung Exynos')
    conflict=bool(matches and any(CATALOG.get(c) not in (None,'Samsung Exynos') for c in codes))
    return {'samsung_reported':samsung,'reported_model':info.get('model') if samsung else None,'exynos_matches':matches,'status':'conflict' if conflict else 'catalog_match' if matches else 'unknown','exact_chip_confirmed':False}


def firmware_kind(name):
    match=re.match(r'^(HOME_CSC|CSC|BL|AP|CP)(?:_|\.|$)',Path(name).name.upper())
    return match.group(1) if match else 'unknown'


def inspect_archive(path, expected_sha256=None):
    path=Path(path)
    if expected_sha256 is not None and not re.fullmatch(r'[a-fA-F0-9]{64}',expected_sha256): raise ValueError('Invalid SHA-256')
    sha=hashlib.sha256(); size=0
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):
            sha.update(chunk); size+=len(chunk)
        f.seek(max(0,size-4096)); tail=f.read()
        # Recognize a conventional md5sum trailer only; other layouts remain unknown.
        m=re.search(rb'([0-9a-fA-F]{32}) [ *][^\r\n\x00]+\r?\n?\Z',tail)
        md5_match=None
        if path.name.lower().endswith('.md5') and m:
            end=size-len(tail)+m.start(); f.seek(0); h=hashlib.md5(usedforsecurity=False); remaining=end
            while remaining:
                chunk=f.read(min(remaining,1024*1024))
                if not chunk: raise ValueError('File changed during inspection')
                h.update(chunk); remaining-=len(chunk)
            md5_match=h.hexdigest()==m.group(1).decode().lower()
    entries=[]; error=None; truncated=False
    try:
        with tarfile.open(path,'r:') as archive:
            for member in archive:
                if len(entries)>=10000: truncated=True; break
                entries.append({'name':member.name,'size':member.size,'regular_file':member.isfile()})
    except (tarfile.TarError,OSError,ValueError) as exc: error=str(exc)
    return {'name':path.name,'kind':firmware_kind(path.name),'size':size,'sha256':sha.hexdigest(),'sha256_matches':None if expected_sha256 is None else sha.hexdigest()==expected_sha256.lower(),'md5_matches':md5_match,'entries':entries,'tar_error':error,'listing_truncated':truncated,'signature_verified':False,'compatibility':'unknown'}


def main():
    p=argparse.ArgumentParser(); p.add_argument('path'); p.add_argument('--expected-sha256'); a=p.parse_args(); print(json.dumps(inspect_archive(a.path,a.expected_sha256),indent=2))
if __name__=='__main__': main()
