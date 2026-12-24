"""Where do two compiles differ? Lists the parts of every compiled unit that end up in the app, as checksums.
usage: parts.py save objects-folder parts.json   or   parts.py compare objects-folder parts.json"""
import collections
import hashlib
import json
from pathlib import Path
import struct
import sys


def sections(data):
    """Name, flags, type and contents of each section of a 64-bit ELF file."""
    offset, = struct.unpack_from('<Q', data, 0x28)
    size, count, names = struct.unpack_from('<HHH', data, 0x3A)
    if count == 0 and offset:  # more than 65,279 sections
        count, = struct.unpack_from('<Q', data, offset + 32)
    if names == 0xFFFF:
        names, = struct.unpack_from('<I', data, offset + 40)
    head = [struct.unpack_from('<IIQQQQ', data, offset + i * size) for i in range(count)]
    table = head[names][4]
    for name, kind, flags, _, at, length in head:
        text = data[table + name:data.index(b'\0', table + name)].decode()
        yield text, kind, flags, b'' if kind == 8 else data[at:at + length], length


def loaded(path):
    """The parts that are loaded into memory: code and data, not labels or debugging notes."""
    out = collections.OrderedDict()
    for name, kind, flags, body, length in sections(path.read_bytes()):
        if flags & 2 and length:
            key = name
            while key in out:
                key += '+'
            out[key] = [length, hashlib.sha256(body).hexdigest()[:10]]
    return out


def units(folder):
    return {p.parent.name + '/' + p.name: p for p in folder.glob('*/*.o')}


def digest(parts):
    return hashlib.sha256(json.dumps(sorted(parts.items())).encode()).hexdigest()[:12]


def label(path):
    return sorted({x.decode() for n, _, _, body, _ in sections(path.read_bytes()) if n == '.comment' for x in body.split(b'\0') if x})


def main(what, folder, file):
    folder = Path(folder)
    here = units(folder)
    whole = {n: [length, hashlib.sha256(body).hexdigest()[:16]] for n, _, _, body, length in sections((folder / 'libmain.so').read_bytes()) if n}
    if what == 'save':
        Path(file).write_text(json.dumps(dict(library=whole, units={n: digest(loaded(p)) for n, p in here.items()}), indent=0))
        print(len(here), 'units saved', label(next(iter(here.values()))))
        return
    want = json.loads(Path(file).read_text())
    print('LIBRARY PARTS THAT DIFFER', {n: [want['library'].get(n), whole.get(n)] for n in {**want['library'], **whole} if want['library'].get(n) != whole.get(n)})
    bad = [n for n in sorted(here, key=lambda x: int(x.split('/')[0])) if digest(loaded(here[n])) != want['units'].get(n)]
    print(len(here), 'units,', len(bad), 'differ', 'missing', set(want['units']) - set(here))
    print('compiler', label(here['250/' + [n for n in here if n.startswith('250/')][0].split('/')[1]]))
    for n in bad[:60]:
        print('UNIT', n, json.dumps(loaded(here[n]))[:6000])


if __name__ == '__main__':
    main(*sys.argv[1:4])
