"""Source the packaged C++ runtime from the required NDK, preserving its own build ID."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess

import host

SOURCE = 'f9992c4ba6b7c5a716e3a202fceb1ce029d6a2b0605838ac6b3219f489dd7970'
RUNTIME = '9ee5e2dd1e2b1530257367d49bfbaecfa6d3f79e2f3b67ac956347f58ab000a6'
CODE = 'ede3a608500e910c0f6a0d373460e398860b21deecc08c16dd940bd73e64b5e3'
BUILD_ID = 'b04675a35ad96f8a9dcaa073e3bd31d4536f00ad'
KEY = 'lib/libc++_shared.so'


def check(ok, message):
    if not ok:
        raise RuntimeError(message)


def validate(data, expected, build_id):
    check(len(data) == 1292440 and sha256(data).hexdigest() == expected, 'Unexpected C++ runtime')
    check(data[888:904] == bytes.fromhex('040000001400000003000000474e5500') and
          data[904:924].hex() == build_id, 'Unexpected GNU build ID')
    check(sha256(data[:904] + data[924:]).hexdigest() == CODE,
          'C++ runtime bytes outside the GNU build ID differ')


def derive(llvm):
    llvm = Path(llvm).resolve()
    library = llvm.parent / 'sysroot/usr/lib/aarch64-linux-android/libc++_shared.so'
    check(library.is_file(), 'Android NDK 27.2.12479018 is incomplete. Install it again.')
    if host.WINDOWS:
        check(sha256(library.read_bytes()).hexdigest() == SOURCE, 'Expected Android NDK 27.2.12479018 for Windows')
    data = subprocess.check_output([llvm / ('llvm-strip' + host.EXE), '--strip-all', '-o', '-', library])
    if not host.WINDOWS and len(data) == 1292440:
        # The same NDK version for another system may carry another build ID. Use the locked one. Everything
        # outside those 20 bytes must still match, which validate checks.
        data = data[:904] + bytes.fromhex(BUILD_ID) + data[924:]
    validate(data, RUNTIME, BUILD_ID)
    return data


def materialize(source, llvm):
    pack = Path(source) / 'pack'
    check(json.loads((pack / 'inputs.json').read_bytes())[KEY] == RUNTIME, 'Invalid C++ runtime lock')
    data = derive(llvm)
    with (pack / KEY).open('xb') as output:
        output.write(data)
