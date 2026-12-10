"""Read-only MediaTek diagnostics; no device commands or loader execution."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from core.detector import snapshot


def identify(devices):
    return [dict(d, platform_hint='MediaTek', confirmed=False) for d in devices if d.get('vid') == '0E8D']


def inspect_file(path):
    path = Path(path)
    digest = hashlib.sha256()
    size = 0
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024*1024), b''):
            digest.update(chunk)
            size += len(chunk)
    return {'name': path.name, 'size': size, 'sha256': digest.hexdigest()}


def inspect_da(path):
    return dict(inspect_file(path), format='Unverified', signature_verified=False, compatibility='Unknown')


def parse_scatter(text):
    platform = None
    partitions = []
    current = None
    for line in text.splitlines():
        match = re.match(r'^\s*(-\s*)?([\w]+)\s*:\s*(.*?)\s*$', line)
        if not match:
            continue
        _, key, value = match.groups()
        value = value.strip('"\'')
        if key == 'platform' and platform is None:
            platform = value
        if key == 'partition_index':
            current = {'partition_index': value}
            partitions.append(current)
        elif current is not None and key in ('partition_name','file_name','linear_start_addr','physical_start_addr','partition_size','region','is_download'):
            current[key] = value
    if not partitions:
        raise ValueError('No supported scatter partition records found')
    warnings = []
    for p in partitions:
        for key in ('linear_start_addr','physical_start_addr','partition_size'):
            if key in p:
                try:
                    n = int(p[key], 16 if p[key].lower().startswith('0x') else 10)
                    if n < 0: raise ValueError()
                    p[key] = n
                except ValueError:
                    warnings.append(f"{p['partition_index']}: invalid {key}")
    return {'platform':platform,'partitions':partitions,'warnings':warnings,'compatibility':'Unknown'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--scan',action='store_true')
    p.add_argument('--scatter',type=Path)
    p.add_argument('--da',type=Path)
    p.add_argument('--expected-sha256')
    a = p.parse_args()
    if not (a.scan or a.scatter or a.da): p.error('Choose --scan, --scatter or --da')
    if a.expected_sha256 and (not a.da or not re.fullmatch('[0-9a-fA-F]{64}',a.expected_sha256)): p.error('Expected SHA-256 requires --da and 64 hex digits')
    result = {}
    try:
        if a.scan: result['devices'] = identify(snapshot().values())
        if a.scatter:
            with a.scatter.open('rb') as f: data=f.read(8*1024*1024+1)
            if len(data)>8*1024*1024: raise ValueError('Scatter exceeds 8 MiB limit')
            result['scatter']=parse_scatter(data.decode('utf-8-sig'))
        if a.da:
            result['da']=inspect_da(a.da)
            if a.expected_sha256: result['da']['hash_matches']=result['da']['sha256']==a.expected_sha256.lower()
    except Exception as exc: p.exit(1,f'Error: {exc}\n')
    print(json.dumps(result,indent=2,ensure_ascii=False))
    return 2 if result.get('da',{}).get('hash_matches') is False else 0

if __name__=='__main__': raise SystemExit(main())
