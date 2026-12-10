"""Read-only archive inventory; never extracts or executes entries."""
import zipfile
import stat
from pathlib import PurePosixPath


def audit_zip(path):
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        seen = set()
        issues = set()
        total = 0
        for entry in entries:
            name = entry.filename.replace('\\', '/')
            parts = PurePosixPath(name).parts
            if name.startswith('/') or '..' in parts or any(':' in p for p in parts):
                issues.add('unsafe_path')
            key = '/'.join(p.rstrip(' .').casefold() for p in parts)
            if key in seen:
                issues.add('duplicate_path')
            seen.add(key)
            if stat.S_ISLNK(entry.external_attr >> 16):
                issues.add('symlink')
            if entry.flag_bits & 1:
                issues.add('encrypted')
            total += entry.file_size
            if entry.file_size > 100 * max(1, entry.compress_size):
                issues.add('high_compression_ratio')
        return {'entries': len(entries), 'uncompressed_bytes': total,
                'issues': sorted(issues), 'contents_verified': False,
                'extraction_authorized': False}
