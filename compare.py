"""Check that this computer compiles exactly what the tested one does, without a game disc.

Everything that would come from the disc is replaced by zeros of the same size, so the result is not a
playable library. Only its checksum is used, and the test package made from it is never signed. usage: compare.py work-folder [expected-checksum]"""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import time

import disc_maps
import engine
import host
import native
import ndk_runtime
import source as sources

ZEROS = {'cab/mesh.bin': 1306368, 'cab/pages.bin': 15204352}


def stand_ins(source):
    for name, size in ZEROS.items():
        (source / name).write_bytes(bytes(size))
    blank = source.parent / 'blank.bin'
    with blank.open('wb') as f:
        f.truncate((37551 + 1741) * 2352)
    disc_maps.SECTOR_SHA = hashlib.sha256(bytes(1741 * 2352)).hexdigest()
    disc_maps.generate(blank, source)
    blank.unlink()


def fingerprint(library):
    data = library.read_bytes()
    engine.require(data[0x340:0x350] == bytes.fromhex('040000001400000003000000474e5500'), 'Unexpected library layout')
    return hashlib.sha256(data[:0x350] + bytes(20) + data[0x364:]).hexdigest()


def main(work, expected=None):
    start = time.monotonic()
    here = Path(__file__).resolve().parent
    sdk, jdk, bt, llvm = engine.tools()
    work = Path(work).resolve()
    work.mkdir(parents=True)
    archives = sources.fetch(work / 'public-source', print, host.opener())
    package = json.loads((here / 'reference.json').read_text(encoding='utf-8-sig'))['package']
    source = work / 'source'
    sources.assemble(here / 'fogbound-source.zip', package, archives, source)
    ndk_runtime.materialize(source, llvm)
    stand_ins(source)
    library = native.run(source, work / 'objects', llvm, lambda n, text: print(n, text, round(time.monotonic() - start), flush=True))
    got = fingerprint(library)
    print('CHECKSUM', got)
    if expected:
        engine.require(got == expected, 'This computer compiles something different from the tested one.')
        print('SAME AS THE TESTED COMPUTER')
    shutil.copyfile(here / 'android.py', source / 'pack/android.py')
    print(engine.call([sys.executable, '-B', source / 'pack/android.py', '--work', work / 'apk', '--native', library,
                       '--sdk', sdk, '--jdk', jdk]))
    print('PACKAGING WORKS. Nothing was signed.')
    return library


if __name__ == '__main__':
    main(*sys.argv[1:3])
