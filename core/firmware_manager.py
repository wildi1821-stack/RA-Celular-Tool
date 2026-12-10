"""Offline firmware inspection; never executes or writes to a device."""
import hashlib
import re
from pathlib import Path
from core.image_metadata import image_metadata
from core.manifest_audit import audit_manifest
from core.firmware_layout import inspect_gpt, inspect_sparse


def inspect(path, expected_sha256='', device_model='', firmware_model=''):
    p = Path(path)
    expected = expected_sha256.strip().lower()
    if expected and not re.fullmatch(r'[0-9a-f]{64}', expected):
        raise ValueError('SHA-256 esperado inválido')
    if not p.is_file():
        raise ValueError('Selecciona un archivo regular')
    name = p.name.lower()
    kind = 'desconocido'
    for suffix, label in [('scatter.txt','Scatter'),('rawprogram.xml','Rawprogram'),('patch.xml','Patch'),('.tar.md5','Samsung TAR.MD5'),('.pac','PAC'),('.img','IMG'),('.bin','BIN'),('.zip','ZIP'),('.tar','TAR')]:
        if name.endswith(suffix):
            kind = label
            break
    h = hashlib.sha256()
    size = 0
    with p.open('rb') as f:
        for block in iter(lambda: f.read(1024*1024), b''):
            h.update(block); size += len(block)
    digest = h.hexdigest()
    match = None if not expected else digest == expected
    model_match = None if not (device_model.strip() and firmware_model.strip()) else device_model.strip().casefold() == firmware_model.strip().casefold()
    warnings = ['Tipo inferido por nombre; análisis interno parcial, firma no verificada.', 'Compatibilidad real no confirmada. No se autoriza escritura.']
    if not size: warnings.append('Archivo vacío.')
    if match is not True: warnings.append('Hash de referencia ausente o no coincidente.')
    if model_match is not True: warnings.append('Modelo ausente o no coincidente.')
    metadata = image_metadata(p)
    if metadata['format'] == 'Android sparse':
        metadata['layout'] = inspect_sparse(p)
    elif metadata['format'] == 'unknown':
        gpt = inspect_gpt(p)
        if gpt: metadata.update(gpt)
    try:
        manifest = audit_manifest(p)
        if manifest is not None: metadata['manifest'] = manifest
    except (ValueError, OSError, SyntaxError) as exc:
        warnings.append('Manifiesto inválido: ' + str(exc))
    return dict(file=p.name, size=size, kind=kind, sha256=digest, hash_matches=match, model_matches=model_match, flash_authorized=False, warnings=warnings, image_metadata=metadata)
