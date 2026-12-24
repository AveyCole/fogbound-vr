"""Assemble one isolated, unsigned native Quest application. Private inputs only."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED

HERE = Path(__file__).resolve().parent
APP = "com.aveycole.fogboundlocal"
ABI = "lib/arm64-v8a/"
SO = ("libSDL2.so", "libopenal.so", "libopenxr_loader.so", "libc++_shared.so")


def require(condition, error):
    if not condition:
        raise SystemExit(error)


def check_pack():
    # Deliberately restrict APK asset collection to reviewed, locked inputs.
    lock = json.loads((HERE / "inputs.json").read_text(encoding="utf-8"))
    actual = {f.relative_to(HERE).as_posix() for folder in ("android", "assets", "lib", "sdl")
              for f in (HERE / folder).rglob("*") if f.is_file()}
    require(actual == set(lock), "Missing or unexpected Android input. Restore the original pack.")
    for path, expected in lock.items():
        f = HERE / path
        require(f.resolve().is_relative_to(HERE) and sha256(f.read_bytes()).hexdigest() == expected,
                f"Modified Android input: {path}")
    return lock


def write_entry(archive, name, data, method=ZIP_DEFLATED):
    # No filesystem paths, variable timestamps or host modes in the archive.
    info = ZipInfo(name)
    info.create_system = 0
    info.external_attr = 32
    archive.writestr(info, data, compress_type=method)


def package(work, native, sdk, jdk):
    lock = check_pack()
    work, native, sdk, jdk = [p.resolve() for p in (work, native, sdk, jdk)]
    require(not work.is_relative_to(HERE), "Choose a build folder outside pack.")
    require(not work.exists() or (work.is_dir() and not any(work.iterdir())),
            "An empty Android output folder is required.")
    work.mkdir(parents=True, exist_ok=True)
    bt = sdk / "build-tools/36.0.0"
    jar = sdk / "platforms/android-36/android.jar"
    suffix = ".exe" if os.name == "nt" else ""
    javac = jdk / "bin" / ("javac" + suffix)
    java = jdk / "bin" / ("java" + suffix)
    aapt = bt / ("aapt2" + suffix)
    align = bt / ("zipalign" + suffix)
    d8 = bt / "lib/d8.jar"
    for path in (jar, javac, java, aapt, align, d8, native):
        require(path.is_file(), f"Required file missing: {path}")
    binary = native.read_bytes()
    require(binary.startswith(b"\x7fELF\x02\x01") and binary[16:20] == b"\x03\x00\xb7\x00"
            and b"\x00SDL_main\x00" in binary, "Expected the native AArch64 SDL_main library.")

    def run(*args):
        subprocess.run(args, check=True, cwd=work)

    android = HERE / "android"
    classes = work / "classes"
    classes.mkdir()
    sources = [HERE / name for name in sorted(lock) if name.endswith(".java")]
    run(javac, "-encoding", "UTF-8", "--release", "8", "-proc:none", "-classpath", jar,
        "-d", classes, *sources)
    java_jar = work / "java.jar"
    with ZipFile(java_jar, "x") as z:
        for f in sorted(classes.rglob("*.class")):
            write_entry(z, f.relative_to(classes).as_posix(), f.read_bytes())
    run(java, "-cp", d8, "com.android.tools.r8.D8", "--min-api", "30", "--lib", jar,
        "--output", work, java_jar)
    require(list(work.glob("*.dex")) == [work / "classes.dex"], "Unexpected dex layout.")
    run(aapt, "compile", "--dir", android / "res", "-o", "icons.zip")
    run(aapt, "link", "-I", jar, "--manifest", android / "AndroidManifest.xml",
        "-o", "resources.apk", "icons.zip")

    entries = {"classes.dex": (work / "classes.dex").read_bytes(), ABI + "libmain.so": binary}
    for name in SO:
        entries[ABI + name] = (HERE / "lib" / name).read_bytes()
    entries.update({name: (HERE / name).read_bytes() for name in lock if name.startswith("assets/")})
    with ZipFile(work / "resources.apk") as res, ZipFile(work / "raw.apk", "x") as apk:
        for name in res.namelist():
            require(name in {"AndroidManifest.xml", "resources.arsc", "res/drawable/night_beam.xml"},
                    f"Unexpected resource {name}")
            entries[name] = res.read(name)
        for name, data in sorted(entries.items()):
            write_entry(apk, name, data, ZIP_STORED if name in res.namelist() else ZIP_DEFLATED)
    candidate = work / "aligned.apk"
    run(align, "-P", "16", "4", "raw.apk", candidate)
    run(align, "-c", "-P", "16", "4", candidate)
    with ZipFile(candidate) as check:
        require(sorted(check.namelist()) == sorted(entries), "Unexpected APK files.")
        for path, expected in entries.items():
            require(check.read(path) == expected, f"Packaged file mismatch: {path}")
        dex = check.read("classes.dex")
        require(("L" + APP.replace(".", "/") + "/MainActivity;").encode() in dex
                and b"SDL_main" in dex and b"glass58" in dex, "Missing Java activity or native bridge.")
    badging = subprocess.check_output([aapt, "dump", "badging", candidate], cwd=work, encoding="utf-8")
    require(f"package: name='{APP}'" in badging and "application-label:'Fogbound XR Local'" in badging
            and "versionCode='1'" in badging and "native-code: 'arm64-v8a'" in badging,
            "Incorrect application identity or architecture.")
    result = candidate.rename(work / "unsigned.apk")
    print(f"Verified {APP}, {len(entries)} files, SHA-256 {sha256(result.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("work", "native", "sdk", "jdk"):
        parser.add_argument("--" + name, required=True, type=Path)
    package(**vars(parser.parse_args()))
