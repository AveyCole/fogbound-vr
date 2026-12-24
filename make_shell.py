"""For developers: compile the Java part and the app's description with the Android tools, and compare them with the ready
files the builder uses. usage: make_shell.py pack-folder sdk-folder jdk-folder empty-work-folder [--write]"""
import os
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

import android

pack, sdk, jdk, work = (Path(a).resolve() for a in sys.argv[1:5])
exe = '.exe' if os.name == 'nt' else ''
tools, api = sdk / 'build-tools/36.0.0', sdk / 'platforms/android-36/android.jar'
work.mkdir(parents=True)


def run(*args):
    subprocess.run(args, check=True, cwd=work)


(work / 'classes').mkdir()
sources = sorted((p for d in ('android', 'sdl') for p in (pack / d).rglob('*.java')), key=lambda p: p.relative_to(pack).as_posix())
run(jdk / ('bin/javac' + exe), '-encoding', 'UTF-8', '--release', '8', '-proc:none', '-classpath', api, '-d', 'classes', *sources)
with ZipFile(work / 'java.jar', 'x') as z:
    for f in sorted((work / 'classes').rglob('*.class')):
        z.writestr(ZipInfo(f.relative_to(work / 'classes').as_posix()), f.read_bytes(), ZIP_DEFLATED)
run(jdk / ('bin/java' + exe), '-cp', tools / 'lib/d8.jar', 'com.android.tools.r8.D8', '--min-api', '30', '--lib', api, '--output', work, 'java.jar')
run(tools / ('aapt2' + exe), 'compile', '--dir', pack / 'android/res', '-o', 'icons.zip')
run(tools / ('aapt2' + exe), 'link', '-I', api, '--manifest', pack / 'android/AndroidManifest.xml', '-o', 'resources.apk', 'icons.zip')
different = []
with ZipFile(work / 'resources.apk') as z:
    assert set(z.namelist()) | {'classes.dex'} == set(android.SHELL), z.namelist()
    for name in android.SHELL:
        data = (work / name).read_bytes() if name == 'classes.dex' else z.read(name)
        ready = pack / 'shell' / name
        if '--write' in sys.argv:
            ready.parent.mkdir(parents=True, exist_ok=True)
            ready.write_bytes(data)
        elif ready.read_bytes() != data:
            different.append(name)
if different:
    sys.exit('Different from the ready files: ' + ', '.join(different))
print('The ready app files match their source')
