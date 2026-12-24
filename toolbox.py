"""The compiler, signing and USB tools. They come with the builder in tools.zip and are unpacked once.

Every file is checked against a list, and that list against tools.json. If you work from the source code and have no
tools.zip, or name your own tools in local.json, the installed Android tools are used instead."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import shutil
import tempfile
import time
from typing import NamedTuple
import zipfile

import host

HERE = Path(__file__).resolve().parent
NDK = 'ndk/27.2.12479018/toolchains/llvm/prebuilt/'
SPACE = 900 * 1024 ** 2


class Tools(NamedTuple):
    llvm: Path  # the folder with clang, the linker and their helpers
    java: Path
    keytool: Path
    apksigner: Path
    adb: Path


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def bundled(folder):
    java = folder / ('java' if host.WINDOWS else 'java-' + platform.machine()) / 'bin'
    return Tools(folder / 'llvm/bin', java / ('java' + host.EXE), java / ('keytool' + host.EXE), folder / 'apksigner.jar',
                 folder / 'adb' / ('adb' + host.EXE))


def installed(config):
    sdk = Path(config.get('sdk') or os.getenv('ANDROID_HOME') or os.getenv('ANDROID_SDK_ROOT') or host.sdk_folder())
    studio = host.studio_java()
    java = Path(config.get('jdk') or (studio if studio.is_dir() else os.getenv('JAVA_HOME') or HERE / 'jdk')) / 'bin'
    return Tools(sdk / NDK / host.NDK_HOST / 'bin', java / ('java' + host.EXE), java / ('keytool' + host.EXE),
                 sdk / 'build-tools/36.0.0/lib/apksigner.jar', sdk / 'platform-tools' / ('adb' + host.EXE))


def check(tools):
    for f in [tools.llvm / (n + host.EXE) for n in ('clang', 'ld.lld', 'llvm-ar', 'llvm-objcopy', 'llvm-strip')] + list(tools[1:]):
        require(f.is_file(), 'Missing build tool: ' + str(f) + '  Download the complete builder from the Releases page, or see '
                '"Work from the source code" in README.md.')
    return tools


def read_list(data, lock):
    require(digest(data) == lock, 'The build tools do not belong to this builder. Download the builder again.')
    files = json.loads(data)
    for name in files:
        parts = PurePosixPath(name).parts
        require(name == '/'.join(parts) and not name.startswith('/') and '..' not in parts and not set(name) & set('\\:'), 'Unsafe name in tools.zip')
    return files


def intact(folder, lock):
    try:
        files = read_list((folder / 'list.json').read_bytes(), lock)
        same = lambda n: digest((folder / n).read_bytes()) == files[n][0]
        with ThreadPoolExecutor(8) as workers:
            return all(workers.map(same, files))
    except (OSError, RuntimeError, ValueError):
        return False


def move(old, new):
    # A virus scanner may hold a new file open for a moment.
    for attempt in range(40):
        try:
            return old.rename(new)
        except PermissionError:
            if attempt == 39:
                raise
            time.sleep(.5)


def unpack(archive, lock, home):
    folder = home / ('tools-' + lock[:12])
    if intact(folder, lock):
        return folder
    home.mkdir(parents=True, exist_ok=True)
    require(shutil.disk_usage(home).free > SPACE, 'Not enough free space to unpack the build tools. They need about 500 MB.')
    fresh = Path(tempfile.mkdtemp(prefix='tools-new-', dir=home))
    try:
        with zipfile.ZipFile(archive) as z:
            index = z.read('list.json')
            files = read_list(index, lock)
            require(set(z.namelist()) == set(files) | {'list.json'}, 'Unexpected file in tools.zip')
            for parent in {(fresh / name).parent for name in files}:
                parent.mkdir(parents=True, exist_ok=True)

            def place(name):
                data = z.read(name)
                require(digest(data) == files[name][0], 'Damaged build tool: ' + name + '. Download the builder again.')
                (fresh / name).write_bytes(data)
                if files[name][1] and not host.WINDOWS:
                    (fresh / name).chmod(0o755)
            with ThreadPoolExecutor(8) as workers:
                list(workers.map(place, files))
        (fresh / 'list.json').write_bytes(index)
        if folder.exists():
            shutil.rmtree(folder)  # an incomplete copy of the same tools, made here earlier
        move(fresh, folder)
    except zipfile.BadZipFile:
        raise RuntimeError('tools.zip is damaged. Download the builder again.') from None
    finally:
        shutil.rmtree(fresh, ignore_errors=True)
    return folder


def find(config, home, say=lambda text: None):
    archive = HERE / 'tools.zip'
    if archive.is_file() and not config.get('sdk'):
        lock = json.loads((HERE / 'tools.json').read_text(encoding='utf-8')).get('windows' if host.WINDOWS else 'mac' if host.MAC else '')
        require(lock, 'This download has no build tools for this kind of computer.')
        if not (home / ('tools-' + lock[:12])).is_dir():
            say('Unpacking the build tools, the first time only')
        return check(bundled(unpack(archive, lock, home)))
    return check(installed(config))
