"""For developers: make the tools and Python that the downloads bring, from the official files at fixed versions.

usage: get_tools.py mac|windows-python cache-folder output-folder [jlink-program]
The files are downloaded into the cache folder if they are not there yet, and always checked. Read the licence of each one
first. A Mac's Java runtimes are made with jlink, which must be of the same Java version. Without a jlink program, the one in
the Mac download is used."""
import hashlib
import os
from pathlib import Path, PurePosixPath
import platform
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import zipfile

import host
import make_tools

CORRETTO = 'https://corretto.aws/downloads/resources/17.0.21.1.2/amazon-corretto-17.0.21.1.2-macosx-%s.tar.gz'
STANDALONE = 'https://github.com/astral-sh/python-build-standalone/releases/download/20261215/cpython-3.14.11%%2B20261215-%s-apple-darwin-install_only_stripped.tar.gz'
GOOGLE = 'https://dl.google.com/android/repository/'
FILES = {
    'python-3.14.11-embed-amd64.zip': ('https://www.python.org/ftp/python/3.14.11/python-3.14.11-embed-amd64.zip', '52b9775fe08eb7344068fb2ea161482cd78fdccbbe921603271cd60aaaec5964'),
    'python-arm64.tar.gz': (STANDALONE % 'aarch64', '31560ea435133f1f81691492e56a84471e618ce242a835eb87e24c79c57c993c'),
    'python-x86_64.tar.gz': (STANDALONE % 'x86_64', '9e108fdb39f20ebcd1e618c3ece8d34e9b98731429e5f81729c867e94604b191'),
    'corretto-macosx-aarch64.tar.gz': (CORRETTO % 'aarch64', '111f743800958e4b013f46a53c7f86dd43a0815a0ca8407a52ed699d2d855b60'),
    'corretto-macosx-x64.tar.gz': (CORRETTO % 'x64', '015521f588ea39cb595a05b8b40ae7151ee6b68ea56813f3011924e2e21cfcb0'),
    'platform-tools_r37.0.4-darwin.zip': (GOOGLE + 'platform-tools_r37.0.4-darwin.zip', 'afc79bd65189cd57bbd55ee86cecbf5ceac7df986eb44c089fe20b2797112045'),
    'android-ndk-r27c-darwin.zip': (GOOGLE + 'android-ndk-r27c-darwin.zip', '8c5685457c58a88527367d46d3f14e8c727d962c39f85344cff0c0768a73c3b7'),
    # The signing tool is the same Java program for every system. The download brings it with this package's notice.
    'build-tools_r36_windows.zip': (GOOGLE + 'build-tools_r36_windows.zip', None),
}
APKSIGNER = '3716d9311e55d2b0918a2fd9d54ba9e406c5f6abeea700b287f11259bc163dec'
SIGNER_NOTICE = '2df581726e404bf9f5385107b650f6bf7800945348745ea54b7970d98e816b86'


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for data in iter(lambda: f.read(1 << 20), b''):
            h.update(data)
    return h.hexdigest()


def get(name, cache):
    url, expected = FILES[name]
    path = cache / name
    if not path.is_file():
        print('Downloading', name, flush=True)
        part = cache / (name + '.part')
        with host.opener()(url, timeout=120) as r, part.open('wb') as f:
            shutil.copyfileobj(r, f, 1 << 20)
        part.rename(path)
    assert expected in (None, digest(path)), 'Unexpected file: ' + name
    return path


def unzip(path, out, wanted):
    """Unpack the wanted files. Links become copies of the file they name."""
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        for i in z.infolist():
            if i.is_dir() or not wanted(i.filename):
                continue
            source = i
            while stat.S_ISLNK(source.external_attr >> 16):
                parts = []
                for p in (PurePosixPath(source.filename).parent / z.read(source).decode()).parts:
                    parts = parts[:-1] if p == '..' else parts + [p]
                if '/'.join(parts) not in names:
                    break
                source = z.getinfo('/'.join(parts))
            else:
                target = out / i.filename
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(z.read(source))


def as_packed(folder):
    """The runtimes in the download were made on Windows, where jlink writes links and line ends differently."""
    for f in folder.glob('legal/*/*'):
        if f.is_symlink():
            text = 'Please see ' + os.readlink(f).replace('/', '\\') + '\r\n'
            f.unlink()
            f.write_bytes(text.encode('ascii'))
    release = folder / 'release'
    release.write_bytes(release.read_bytes().replace(b'\r\n', b'\n').replace(b'\n', b'\r\n'))


def java(archive, out, jlink):
    """A small Java runtime for one kind of Mac."""
    with tarfile.open(archive) as t:
        for m in t:
            name = m.name.split('/Contents/Home/')[-1]
            if m.isfile() and '/Contents/Home/' in m.name and (name.startswith(('jmods/', 'bin/jlink', 'lib/')) or name in ('LICENSE', 'ASSEMBLY_EXCEPTION', 'ADDITIONAL_LICENSE_INFO')):
                target = out / 'jdk' / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(t.extractfile(m).read())
                target.chmod(0o755)
    folder = out / 'runtime'
    subprocess.run([jlink or out / 'jdk/bin/jlink', '--module-path', out / 'jdk/jmods', '--add-modules', 'java.base,java.logging', '--strip-debug',
                    '--no-man-pages', '--no-header-files', '--compress=2', '--output', folder], check=True)
    as_packed(folder)
    for name in ('LICENSE', 'ASSEMBLY_EXCEPTION', 'ADDITIONAL_LICENSE_INFO'):
        if (out / 'jdk' / name).is_file():
            shutil.copyfile(out / 'jdk' / name, folder / 'legal' / name)
    return folder


def mac(cache, out, jlink=None, signer=None):
    with tempfile.TemporaryDirectory(dir=cache) as t:
        t = Path(t)
        root = 'android-ndk-r27c/'
        llvm = root + 'toolchains/llvm/prebuilt/darwin-x86_64/'
        keep = (llvm + 'lib/clang/18/include/', llvm + 'lib/clang/18/lib/linux/', llvm + 'sysroot/')
        programs = {llvm + 'bin/' + n for n in make_tools.PROGRAMS} | {root + 'NOTICE', root + 'NOTICE.toolchain', llvm + 'NOTICE'}
        unzip(get('android-ndk-r27c-darwin.zip', cache), t, lambda n: n in programs or n.startswith(keep) or
              (n.startswith(llvm + 'lib/') and n.endswith('.dylib') and n.count('/') == llvm.count('/') + 1))
        unzip(get('platform-tools_r37.0.4-darwin.zip', cache), t, lambda n: n in ('platform-tools/adb', 'platform-tools/NOTICE.txt'))
        if not signer:
            unzip(get('build-tools_r36_windows.zip', cache), t, lambda n: n.endswith(('/lib/apksigner.jar', '/NOTICE.txt')))
            signer = next(t.glob('*/lib/apksigner.jar')).parent.parent
        assert (digest(Path(signer) / 'lib/apksigner.jar'), digest(Path(signer) / 'NOTICE.txt')) == (APKSIGNER, SIGNER_NOTICE), 'Unexpected signing tool'
        packs = dict(arm64=get('corretto-macosx-aarch64.tar.gz', cache), x86_64=get('corretto-macosx-x64.tar.gz', cache))
        if not jlink:
            jlink = java(packs[platform.machine()], t / 'own', None).parent / 'jdk/bin/jlink'
        runtimes = ['java-%s=%s' % (n, java(p, t / n, jlink)) for n, p in packs.items()]
        make_tools.main('mac', out / 'tools.zip', t / llvm, signer, t / 'platform-tools', *runtimes)
    lines = ''
    for name in ('python-arm64.tar.gz', 'python-x86_64.tar.gz'):
        shutil.copyfile(get(name, cache), out / name)
        lines += FILES[name][1] + '  ' + name + '\n'
    (out / 'python.sha256').write_text(lines, encoding='ascii', newline='\n')


def windows_python(cache, out):
    """Python's own embeddable package, told to look for the builder's files one folder up."""
    with zipfile.ZipFile(get('python-3.14.11-embed-amd64.zip', cache)) as z:
        z.extractall(out)
    paths = out / 'python314._pth'
    text = paths.read_text(encoding='ascii')
    assert text.startswith('python314.zip\n.\n'), text
    paths.write_text(text.replace('python314.zip\n.\n', 'python314.zip\n.\n..\n', 1), encoding='ascii', newline='\n')


if __name__ == '__main__':
    kind, cache, out = sys.argv[1], *(Path(a).resolve() for a in sys.argv[2:4])
    cache.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True)
    dict(mac=mac)[kind](cache, out, *sys.argv[4:]) if kind == 'mac' else windows_python(cache, out)
