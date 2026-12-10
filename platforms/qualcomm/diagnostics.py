"""Offline Qualcomm firmware inventory; never executes a programmer."""
import argparse
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from core.processor_detector import CATALOG


def identify_usb(devices):
    return [dict(d, platform_hint='Qualcomm', edl_hint=d.get('pid')=='9008', confirmed=False)
            for d in devices if d.get('vid')=='05C6']


def identify_cpu(info):
    codes = sorted({str(info.get(k) or '').strip().upper() for k in ('soc','platform')} - {''})
    matches = [c for c in codes if CATALOG.get(c)=='Qualcomm']
    return {'matches':matches,'families':sorted({re.match(r'[A-Z]+',c).group() for c in matches}),
            'status':'conflict' if len(matches)>1 or (matches and any(CATALOG.get(c) not in (None,'Qualcomm') for c in codes)) else 'catalog_match' if matches else 'unknown'}


def inspect_firehose(path, expected=None):
    path=Path(path)
    if expected is not None and not re.fullmatch(r'[a-fA-F0-9]{64}',expected):
        raise ValueError('Invalid SHA-256')
    h=hashlib.sha256(); size=0
    with path.open('rb') as f:
        header=f.read(4); f.seek(0)
        for chunk in iter(lambda:f.read(1024*1024),b''):
            h.update(chunk); size+=len(chunk)
    digest=h.hexdigest()
    return {'name':path.name,'size':size,'sha256':digest,'hash_matches':None if expected is None else digest==expected.lower(), 'format_hint':'ELF' if header==b'\x7fELF' else 'unknown','signature_verified':False,'compatibility':'unknown'}


def inspect_xml(path, kind):
    if kind not in ('program','patch'): raise ValueError('Unsupported kind')
    with Path(path).open('rb') as f: data=f.read(8*1024*1024+1)
    if len(data)>8*1024*1024: raise ValueError('XML too large')
    text=data.decode('utf-8-sig')
    if re.search(r'<!\s*(DOCTYPE|ENTITY)',text,re.I): raise ValueError('DTD not allowed')
    root=ET.fromstring(text)
    rows=[]
    for node in root.iter(kind):
        rows.append({k:node.get(k) for k in ('label','filename','physical_partition_number','num_partition_sectors','SECTOR_SIZE_IN_BYTES') if node.get(k) is not None})
    if not rows: raise ValueError('No supported records')
    return {'kind':kind,'count':len(rows),'records':rows,'compatibility':'unknown'}


def main():
    p=argparse.ArgumentParser(); g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--firehose'); g.add_argument('--rawprogram'); g.add_argument('--patch'); p.add_argument('--expected-sha256'); a=p.parse_args()
    if a.expected_sha256 and not a.firehose: p.error('--expected-sha256 requires --firehose')
    result=inspect_firehose(a.firehose,a.expected_sha256) if a.firehose else inspect_xml(a.rawprogram or a.patch,'program' if a.rawprogram else 'patch')
    print(json.dumps(result,indent=2))
if __name__=='__main__': main()
