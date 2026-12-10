"""Offline firmware inventory; no downloads or device writes."""
from pathlib import Path
from core.firmware_manager import inspect

SUFFIXES={'.img','.bin','.zip','.pac','.tar','.md5','.xml','.txt'}

def inventory(directory, limit=100):
    root=Path(directory)
    if not root.is_dir() or not 1 <= limit <= 1000:
        raise ValueError('Directorio o límite inválido')
    files=[]; errors=[]; truncated=False
    for p in sorted(root.iterdir()):
        if p.is_symlink() or not p.is_file() or p.suffix.lower() not in SUFFIXES:
            continue
        if len(files)+len(errors)>=limit:
            truncated=True; break
        try:
            files.append(inspect(p))
        except (OSError,ValueError) as exc:
            errors.append({'file':p.name,'error':str(exc)})
    return {'files':files,'errors':errors,'truncated':truncated,'scope':'directorio local, sin subcarpetas'}
