"""Independent, read-only image header inspection. No signature verification."""
import struct
import zipfile
from pathlib import Path
from core.archive_audit import audit_zip


def image_metadata(path):
    p = Path(path)
    size = p.stat().st_size
    with p.open('rb') as f:
        h = f.read(4096)
    result = {'format': 'unknown', 'size': size, 'signature_verified': False}
    if h.startswith(b'ANDROID!') and len(h) >= 44:
        result.update(format='Android boot', header_version=struct.unpack_from('<I', h, 40)[0])
    elif h.startswith(b'VNDRBOOT') and len(h) >= 16:
        result.update(format='Android vendor boot', header_version=struct.unpack_from('<I', h, 8)[0])
    elif h.startswith(b'AVB0') and len(h) >= 256:
        result.update(format='AVB metadata', required_version=list(struct.unpack_from('>II', h, 4)))
    elif h.startswith(b'CrAU') and len(h) >= 20:
        version, manifest = struct.unpack_from('>QQ', h, 4)
        header = 24 if version == 2 else 20
        result.update(format='OTA payload', version=version, manifest_bytes=manifest, header_plausible=version in (1,2) and header+manifest <= size)
    elif h.startswith(b'\x3a\xff\x26\xed') and len(h) >= 28:
        _,major,minor,fh,ch,block,blocks,chunks,crc=struct.unpack_from('<I4H4I',h)
        result.update(format='Android sparse', major=major, expanded_bytes=block*blocks, chunks=chunks, header_plausible=major==1 and 28<=fh<=size and ch>=12 and block>0 and block%4==0)
    elif h.startswith(b'\x7fELF') and len(h)>=16:
        result.update(format='ELF', bits={1:32,2:64}.get(h[4]), byte_order={1:'little',2:'big'}.get(h[5]))
    elif h.startswith(b'\x28\xb5\x2f\xfd'):
        result.update(format='Zstandard')
    elif h.startswith((b'070701',b'070702')):
        result.update(format='CPIO newc')
    elif h.startswith((b'RKFW', b'RKAF')):
        result.update(format='Rockchip ' + h[:4].decode('ascii'), header_only=True)
    elif h.startswith(b'PK\x03\x04'):
        try:
            with zipfile.ZipFile(p) as z:
                names=set(z.namelist())
                result.update(format='ZIP', entries=len(z.infolist()), ota_payload='payload.bin' in names, ota_metadata='META-INF/com/android/metadata' in names)
            result['archive_audit'] = audit_zip(p)
        except zipfile.BadZipFile:
            result.update(format='ZIP damaged')
    return result
