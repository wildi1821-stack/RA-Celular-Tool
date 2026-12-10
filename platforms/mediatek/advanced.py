"""Offline MTK catalog and conservative firmware consistency checks."""
import re
from .diagnostics import parse_scatter

GROUPS = {
    'MT67xx': 'MT6735 MT6737 MT6739 MT6750 MT6752 MT6753 MT6755 MT6757 MT6761 MT6762 MT6763 MT6765 MT6768 MT6769 MT6771 MT6779 MT6781 MT6785 MT6789 MT6795 MT6797 MT6799',
    'MT68xx': 'MT6833 MT6853 MT6873 MT6877 MT6879 MT6883 MT6885 MT6889 MT6891 MT6893 MT6895 MT6896',
    'MT69xx': 'MT6983 MT6985 MT6989 MT6991',
}
CATALOG = {code: group for group, codes in GROUPS.items() for code in codes.split()}

def identify(info):
    codes = sorted({str(info.get(k) or '').strip().upper() for k in ('soc','platform')} & CATALOG.keys())
    return {'codes':codes, 'families':sorted({CATALOG[c] for c in codes}), 'status':'reported_match' if len(codes)==1 else 'ambiguous' if codes else 'unknown', 'hardware_verified':False}

def firmware_report(text, info):
    report = parse_scatter(text)
    device = identify(info)
    platform = str(report.get('platform') or '').upper()
    status = 'unknown'
    if platform in CATALOG and len(device['codes']) == 1:
        status = 'reported_code_match' if platform == device['codes'][0] else 'reported_code_mismatch'
    names = set()
    for part in report['partitions']:
        name = part.get('partition_name')
        if not name: report['warnings'].append('Missing partition name')
        elif name in names: report['warnings'].append('Duplicate partition name: '+name)
        names.add(name)
        if part.get('partition_size') == 0: report['warnings'].append('Zero partition size: '+str(name))
    return dict(report, device=device, platform_comparison=status, compatibility='Unknown', flash_authorized=False)
