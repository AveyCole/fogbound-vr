"""Generate map data sections locally from verified Mode 2 Form 1 sectors."""
from pathlib import Path
import json,struct,hashlib
LAYOUT=Path(__file__).with_name('layout.json')
def camera(data):
    if len(data)!=1224:raise ValueError('Camera size')
    refs={0:'0',0x800ba3c8:'g_SysWork+0x490'}
    for address in [0x800ed238,0x800ed244,0x800ed25c,0x800ed268,0x800f4b30]:
        refs[address]=f's_Vec_{address:08X}'
    for row in range(0,len(data),68):
        yield '.long %d,0'%struct.unpack_from('<I',data,row)
        for base in (row+4,row+36):
            for k in (base,base+8):
                a,v=struct.unpack_from('<II',data,k)
                if a not in refs:raise ValueError('Unknown camera target')
                yield '.quad '+refs[a]
                yield '.long %d'%v
                if k==base:yield '.zero 4'
            yield '.long %d,%d,%d,%d'%struct.unpack_from('<4I',data,base+16)
            yield '.zero 4'
def generate(disc,source):
    layout=json.loads(LAYOUT.read_bytes())
    with disc.open('rb') as f:
        f.seek(37551*2352)
        raw=f.read(1741*2352)
    if len(raw)!=1741*2352 or hashlib.sha256(raw).hexdigest()!=SECTOR_SHA:raise ValueError('Invalid map sectors')
    data=b''.join(raw[k+24:k+2072] for k in range(0,len(raw),2352))
    payload=source/'mapblocks.bin'
    payload.write_bytes(data)
    jobs=json.loads((source/'plan.json').read_bytes())['jobs']
    paths={Path(p).name[:8]:source/p for _,p in jobs if p.endswith('_extracted_data.c')}
    if paths.keys()!=layout.keys() or len(paths)!=43:raise ValueError('Map coverage mismatch')
    for mp,rows in layout.items():
        lines=[]
        for name,kind,alignment,size,local,offset,n in rows:
            flags='a' if kind=='rodata' else 'aw'
            tag='nobits' if kind=='bss' else 'progbits'
            lines.extend([f'.section .{kind}.{name},"{flags}",%{tag}',f'.balign {alignment}',('.local ' if local else '.global ')+name,f'.type {name},%object',name+':'])
            if offset+n>len(data) or n>size:raise ValueError(name)
            if mp=='map7_s03' and name=='D_800ED274':
                lines.extend(camera(data[offset:offset+n]))
            else:
                if n:lines.append(f'.incbin "mapblocks.bin",{offset},{n}')
                if n<size:lines.append(f'.zero {size-n}')
            lines.extend([f'.size {name},.-{name}',f'.if (. - {name}) != {size}','.error "incorrect size"','.endif'])
        paths[mp].parent.mkdir(exist_ok=True,parents=True)
        with paths[mp].open('x',encoding='ascii') as f:f.write('\n'.join(lines)+'\n')

SECTOR_SHA='dfccc534c6e5dd8695ccd0ef4b98f79231dfb9e34cac0f3dceaeb92932150999'
