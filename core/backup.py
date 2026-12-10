"""Authorized shared-storage backup, with explicit device and folder selection."""
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from .android_detector import parse_devices

FOLDERS = ('DCIM', 'Pictures', 'Download', 'Documents', 'Movies', 'Music')

def run(tool, args):
    p = subprocess.run([str(tool), *args], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=3600, check=True)
    return p.stdout, p.stderr

def authorize(serial, folder, confirmed, tool, runner):
    if confirmed is not True or folder not in FOLDERS or not serial or serial.startswith('-') or any(c.isspace() for c in serial):
        raise ValueError('Selección o confirmación inválida')
    out, _ = runner(tool, ['devices', '-l'])
    matches = [d for d in parse_devices(out) if d['serial'] == serial]
    if len(matches) != 1 or matches[0]['state'] != 'device':
        raise RuntimeError('Dispositivo no autorizado o ausente')

def inventory(root):
    if root.is_symlink() or getattr(root, 'is_junction', lambda: False)():
        raise ValueError('Raíz de respaldo enlazada no admitida')
    result = []
    for p in sorted(root.rglob('*')):
        if p.is_symlink() or getattr(p, 'is_junction', lambda: False)():
            raise ValueError('Enlace no admitido')
        if p.is_file():
            with p.open('rb') as f:
                digest = hashlib.file_digest(f, 'sha256').hexdigest()
            result.append({'path': p.relative_to(root).as_posix(), 'size': p.stat().st_size, 'sha256': digest})
    return result

def backup(serial, folder, destination, confirmed=False, tool='adb', runner=run):
    authorize(serial, folder, confirmed, tool, runner)
    root = Path(destination)
    root.mkdir(parents=True, exist_ok=False)
    data = root / 'files'
    runner(tool, ['-s', serial, 'pull', '/sdcard/'+folder, str(data)])
    if not data.is_dir(): raise RuntimeError('No se recibió una carpeta')
    report = {'serial':serial, 'folder':folder, 'timestamp':datetime.now(timezone.utc).isoformat(), 'files':inventory(data)}
    (root/'manifest.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    return report

def restore(serial, source, confirmed=False, tool='adb', runner=run):
    root = Path(source)
    report = json.loads((root/'manifest.json').read_text(encoding='utf-8'))
    folder = report['folder']
    authorize(serial, folder, confirmed, tool, runner)
    if report['serial'] != serial or not (root/'files').is_dir() or inventory(root/'files') != report['files']:
        raise ValueError('Respaldo alterado o dispositivo distinto')
    # New timestamped folder avoids overwriting original personal files.
    target = '/sdcard/Download/RA_restore_'+datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f')
    runner(tool, ['-s',serial,'push',str(root/'files'),target])
    return {'serial':serial,'destination':target,'status':'transfer_accepted','remote_integrity_verified':False}
