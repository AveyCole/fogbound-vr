"""For developers: gather the open source build tools the builder comes with, unchanged, into tools.zip.

usage: make_tools.py windows|mac output.zip llvm-folder build-tools-folder platform-tools-folder name=java-folder ...
llvm-folder is toolchains/llvm/prebuilt/<system> of Android NDK 27.2.12479018. Each Java folder is a small runtime made with
jlink --add-modules java.base,java.logging --strip-debug --no-man-pages --no-header-files --compress=2
and is stored under the given name: java on Windows, java-arm64 and java-x86_64 on a Mac. Puts the list's checksum in tools.json."""
import hashlib
import json
from pathlib import Path
import sys
import zipfile

HERE = Path(__file__).resolve().parent
PROGRAMS = ('clang', 'ld.lld', 'llvm-ar', 'llvm-objcopy', 'llvm-strip')
TARGET = 'aarch64-linux-android'


def compiler(llvm, windows):
    exe = '.exe' if windows else ''
    for name in PROGRAMS:
        yield 'llvm/bin/' + name + exe, llvm / 'bin' / (name + exe), True
    for library in sorted(llvm.glob('bin/*.dll') if windows else llvm.glob('lib/*.dylib')):
        if 'lldb' not in library.name:
            yield 'llvm/' + library.relative_to(llvm).as_posix(), library, not windows
    headers = llvm / 'sysroot/usr/include'
    for f in sorted(headers.rglob('*')):
        top = f.relative_to(headers).parts[0]
        # Only the Quest's own processor. The netfilter headers have names that differ only in upper and lower case.
        if f.is_file() and 'netfilter' not in f.as_posix() and (top == TARGET or not top.endswith(('-linux-android', '-linux-androideabi'))):
            yield 'llvm/' + f.relative_to(llvm).as_posix(), f, False
    libraries = llvm / 'sysroot/usr/lib' / TARGET
    for f in sorted([*libraries.glob('lib*.so'), *libraries.glob('libc++*.a'), libraries / 'libcompiler_rt-extras.a', *(libraries / '30').glob('*')]):
        if f.is_file():
            yield 'llvm/' + f.relative_to(llvm).as_posix(), f, False
    clang = llvm / 'lib/clang/18'
    for f in sorted([*(clang / 'include').rglob('*'), clang / 'lib/linux/aarch64/libatomic.a', clang / 'lib/linux/aarch64/libunwind.a',
                     clang / 'lib/linux/libclang_rt.builtins-aarch64-android.a']):
        if f.is_file():
            yield 'llvm/' + f.relative_to(llvm).as_posix(), f, False


def gather(windows, llvm, build, usb, java):
    yield from compiler(llvm, windows)
    yield 'apksigner.jar', build / 'lib/apksigner.jar', False
    for name in ('adb.exe', 'AdbWinApi.dll', 'AdbWinUsbApi.dll', 'libwinpthread-1.dll') if windows else ('adb',):
        yield 'adb/' + name, usb / name, True
    for name, folder in java:
        for f in sorted(folder.rglob('*')):
            if f.is_file():
                part = f.relative_to(folder).as_posix()
                yield name + '/' + part, f, part.startswith('bin/') or part.endswith(('.dylib', 'jspawnhelper'))
    yield 'notices/Compiler.txt', llvm / 'NOTICE', False
    yield 'notices/Android NDK.txt', llvm.parents[3] / 'NOTICE', False
    yield 'notices/Android NDK toolchain.txt', llvm.parents[3] / 'NOTICE.toolchain', False
    yield 'notices/Signing tool.txt', build / 'NOTICE.txt', False
    yield 'notices/USB tool.txt', usb / 'NOTICE.txt', False


def main(system, output, llvm, build, usb, *java):
    files, seen = {}, set()
    with zipfile.ZipFile(output, 'x', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        def add(name, data):
            info = zipfile.ZipInfo(name)
            info.create_system = 0
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)
        for name, path, run in gather(system == 'windows', *map(Path, (llvm, build, usb)), [(j.split('=', 1)[0], Path(j.split('=', 1)[1])) for j in java]):
            assert name.lower() not in seen, name
            seen.add(name.lower())
            data = path.read_bytes()
            files[name] = [hashlib.sha256(data).hexdigest(), run]
            add(name, data)
        index = json.dumps(files, indent=0, sort_keys=True).encode()
        add('list.json', index)
    lock = HERE / 'tools.json'
    known = json.loads(lock.read_text()) if lock.is_file() else {}
    known[system] = hashlib.sha256(index).hexdigest()
    lock.write_text(json.dumps(known, indent=2, sort_keys=True) + '\n', encoding='utf-8', newline='\n')
    print(len(files), 'files,', Path(output).stat().st_size, 'bytes,', known[system])


if __name__ == '__main__':
    main(*sys.argv[1:])
