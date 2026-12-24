"""Put the finished library and the reviewed app files into one unsigned Quest app. Needs nothing but Python."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import struct
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED

HERE = Path(__file__).resolve().parent
ABI = 'lib/arm64-v8a/'
SO = ('libSDL2.so', 'libopenal.so', 'libopenxr_loader.so', 'libc++_shared.so')
# The Java part and the app's description, made from android/ and sdl/ by make_shell.py.
SHELL = ('AndroidManifest.xml', 'classes.dex', 'res/drawable/night_beam.xml', 'resources.arsc')


def require(condition, error):
    if not condition:
        raise SystemExit(error)


def check_pack():
    # Only reviewed files with a known checksum may go into the app.
    lock = json.loads((HERE / 'inputs.json').read_text(encoding='utf-8'))
    actual = {f.relative_to(HERE).as_posix() for folder in ('android', 'assets', 'lib', 'sdl', 'shell')
              for f in (HERE / folder).rglob('*') if f.is_file()}
    require(actual == set(lock), 'Missing or unexpected app file.')
    for path, expected in lock.items():
        f = HERE / path
        require(f.resolve().is_relative_to(HERE) and sha256(f.read_bytes()).hexdigest() == expected, f'Changed app file: {path}')
    return lock


def add(archive, name, data, method):
    # No paths, times or settings of this computer in the archive.
    info = ZipInfo(name)
    info.create_system = 0
    info.external_attr = 32
    if method == ZIP_STORED:
        # Android reads these in place, so their data must start at a multiple of four.
        start = archive.fp.tell() + 30 + len(name) + 6
        info.extra = struct.pack('<HHH', 0xd935, 2 + -start % 4, 4) + bytes(-start % 4)
    archive.writestr(info, data, compress_type=method)


def aligned(path):
    with ZipFile(path) as z, path.open('rb') as f:
        for i in z.infolist():
            f.seek(i.header_offset + 26)
            name, extra = struct.unpack('<HH', f.read(4))
            if i.compress_type == ZIP_STORED and (i.header_offset + 30 + name + extra) % 4:
                return False
    return True


def package(work, native):
    lock = check_pack()
    work, native = work.resolve(), native.resolve()
    require(not work.is_relative_to(HERE), 'Choose a build folder outside pack.')
    require(not work.exists() or (work.is_dir() and not any(work.iterdir())), 'An empty output folder is required.')
    work.mkdir(parents=True, exist_ok=True)
    binary = native.read_bytes()
    require(binary.startswith(b'\x7fELF\x02\x01') and binary[16:20] == b'\x03\x00\xb7\x00' and b'\x00SDL_main\x00' in binary,
            'Expected the native AArch64 SDL_main library.')
    entries = {ABI + 'libmain.so': binary}
    entries.update({ABI + name: (HERE / 'lib' / name).read_bytes() for name in SO})
    entries.update({name: (HERE / name).read_bytes() for name in lock if name.startswith('assets/')})
    entries.update({name: (HERE / 'shell' / name).read_bytes() for name in SHELL})
    result = work / 'unsigned.apk'
    with ZipFile(result, 'x') as apk:
        for name, data in sorted(entries.items()):
            add(apk, name, data, ZIP_STORED if name in SHELL and name != 'classes.dex' else ZIP_DEFLATED)
    with ZipFile(result) as check:
        require(check.namelist() == sorted(entries), 'Unexpected files in the app.')
        for name, expected in entries.items():
            require(check.read(name) == expected, f'Packaged file mismatch: {name}')
    require(aligned(result), 'The app file is not aligned.')
    print(f'Packaged {len(entries)} files, SHA-256 {sha256(result.read_bytes()).hexdigest()}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('work', 'native'):
        parser.add_argument('--' + name, required=True, type=Path)
    package(**vars(parser.parse_args()))
