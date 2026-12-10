"""Read-only validation of local firmware layouts; no device communication."""
import struct
import zlib
from pathlib import Path


def inspect_gpt(path):
    p = Path(path)
    size = p.stat().st_size
    with p.open('rb') as f:
        for sector in (512, 4096):
            f.seek(sector)
            h = f.read(sector)
            if not h.startswith(b'EFI PART') or len(h) < 92:
                continue
            length, crc = struct.unpack_from('<II', h, 12)
            result = dict(format='GPT', sector_bytes=sector, header_crc_valid=False, entries_crc_valid=False)
            if not 92 <= length <= len(h):
                return result
            copy = bytearray(h[:length]); copy[16:20] = b'\0'*4
            result['header_crc_valid'] = zlib.crc32(copy) == crc
            lba, count, width, expected = struct.unpack_from('<QIII', h, 72)
            total = count * width
            if not (128 <= width <= 4096 and 0 < total <= 16*1024*1024 and lba*sector+total <= size):
                return result
            f.seek(lba*sector); entries = f.read(total)
            result['entries_crc_valid'] = zlib.crc32(entries) == expected
            result['entry_count'] = count
            result['partitions'] = []
            if result['header_crc_valid'] and result['entries_crc_valid']:
                for offset in range(0,total,width):
                    e = entries[offset:offset+width]
                    if not any(e[:16]): continue
                    first,last = struct.unpack_from('<QQ',e,32)
                    result['partitions'].append(dict(name=e[56:128].decode('utf-16-le',errors='replace').rstrip('\0'), first_lba=first,last_lba=last, range_valid=first<=last and (last+1)*sector<=size))
            return result
    return None


def inspect_sparse(path):
    p = Path(path); size = p.stat().st_size
    with p.open('rb') as f:
        h=f.read(28)
        if len(h)!=28 or h[:4]!=b'\x3a\xff\x26\xed': return None
        _,major,minor,fh,ch,block,blocks,chunks,crc=struct.unpack('<I4H4I',h)
        result=dict(valid=False, chunks_checked=0, expanded_bytes=block*blocks)
        if not (major==1 and 28<=fh<=size and ch>=12 and block>0 and block%4==0 and chunks<=min(1000000,(size-fh)//ch)): return result
        f.seek(fh); seen=0
        for _ in range(chunks):
            data=f.read(12)
            if len(data)!=12: return result
            kind,_,n,total=struct.unpack('<2H2I',data)
            payload={0xcac1:n*block,0xcac2:4,0xcac3:0,0xcac4:4}.get(kind)
            if payload is None or total!=ch+payload or f.tell()-12+total>size or (kind==0xcac4 and n!=0): return result
            f.seek(total-12,1); seen+=n; result['chunks_checked']+=1
            if seen>blocks: return result
        result['valid']=seen==blocks and f.tell()==size
        return result
