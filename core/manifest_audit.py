"""Bounded offline manifest inspection; no device access or execution."""
from pathlib import Path
from platforms.mediatek.advanced import firmware_report
from platforms.qualcomm.diagnostics import inspect_xml

LIMIT = 8 * 1024 * 1024

def audit_manifest(path):
    p = Path(path)
    name = p.name.lower()
    if name.endswith('scatter.txt'):
        with p.open('rb') as f:
            data = f.read(LIMIT + 1)
        if len(data) > LIMIT:
            raise ValueError('Scatter exceeds 8 MiB limit')
        report = firmware_report(data.decode('utf-8-sig'), {})
        return dict(report, format='MediaTek scatter')
    if name.endswith(('rawprogram.xml', 'patch.xml')):
        kind = 'program' if name.endswith('rawprogram.xml') else 'patch'
        return dict(inspect_xml(p, kind), format='Qualcomm XML', flash_authorized=False)
    return None
