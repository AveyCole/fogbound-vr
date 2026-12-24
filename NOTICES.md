# Notices

Fogbound Builder is an unofficial, non-commercial fan project. It is not affiliated with, endorsed by or sponsored by Konami. Silent Hill, and all original game code, artwork, sound and characters, belong to Konami.

## What this download contains

- Our VR code, our changes to the public port, and the builder: GNU GPL, version 3 or later. See `LICENSE`. There is no warranty.
- `fogbound-source.zip` holds our own files. For files that come from the public port or PsyCross, it holds only a file path, line ranges, checksums and the lines we add. It holds no copies of those files.
- `layout.json` and a few of our source files hold facts used to recognise parts of the player's own disc: file positions, sizes, checksums, short object names, measurements and point numbers. They hold no game artwork, sound, text or code.

- `girl.py` holds our own movement instructions for the ghost girl's scene. Her model, artwork and starting pose are read from the player's own disc.

## Build tools in the complete download

The downloads on the Releases page also hold these open source programs, unchanged, so that nothing has to be installed. They are separate programs with their own licences. The full texts are in `tools.zip` under `notices` and `java/legal`, and in the Python folder. The source code on GitHub does not hold them.

| Program | Licence | Source |
|---|---|---|
| Clang, LLD and LLVM tools 18, C++ and Android headers and libraries, from Android NDK r27c | Apache 2.0 with LLVM exceptions, MIT, BSD, Apache 2.0 | <https://android.googlesource.com/toolchain/llvm-project/>, <https://github.com/android/ndk> |
| apksigner, from Android build tools 36.0.0 | Apache 2.0 | <https://android.googlesource.com/platform/tools/apksig/> |
| adb, from Android platform tools. It includes libusb | Apache 2.0. libusb: GNU LGPL 2.1 | <https://android.googlesource.com/platform/packages/modules/adb/>, <https://android.googlesource.com/platform/external/libusb/> |
| Java runtime, part of Amazon Corretto 17.0.21.1.2 (OpenJDK) | GNU GPL 2 with the Classpath Exception | <https://github.com/corretto/corretto-17/tree/17.0.21.1.2> |
| Python. The Mac version is packaged by python-build-standalone | PSF licence | <https://www.python.org/downloads/source/>, <https://github.com/astral-sh/python-build-standalone> |

Android is a trademark of Google LLC. Google, Amazon, the LLVM project and the Python Software Foundation have nothing to do with this project.

## What the builder downloads

- **Silent Hill PC Port**, Copyright (C) 2025-2026 Chris Hardin and the Silent Hill PC Port contributors, <https://github.com/SlickAmogus/sh1pc>, commit `811d12118903c246fe2f3dec171109ffd3cefa70`. The port code is GPL-3.0-or-later. Its decompiled game code comes from [silent-hill-decomp](https://github.com/shdecompilations/silent-hill-decomp). The port's authors claim no copyright over that part and grant no licence for it. Neither do we. See `COPYRIGHT.md` in that repository.
- **PsyCross**, <https://github.com/SlickAmogus/PsyCross>, commit `e85df337f7f7b611b20d7a03667b5d408d5e1945`. MIT licence. See that repository.

## Included in fogbound-source.zip

| Component | Licence | Source |
|---|---|---|
| SDL 2.30.11 | zlib | <https://github.com/libsdl-org/SDL/tree/release-2.30.11> |
| OpenAL Soft 1.24.2, as a separate, replaceable library | GNU LGPL, version 2 or later | <https://github.com/kcat/openal-soft/tree/1.24.2> |
| OpenXR headers and loader, Khronos Group | Apache 2.0 | <https://github.com/KhronosGroup/OpenXR-SDK> |
| Crashed Abandoned Car, by Rashad Ibrahimli. Scaled, door adjusted, recoloured, texture resized | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | <https://sketchfab.com/3d-models/crashed-abandoned-car-game-ready-66ef51a84c9843dda53bf0b4b9020011> |
| Retro Car with Interior, by Bricchi Games. Steering wheel separated, scaled and retextured | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | <https://bricchi-games.itch.io/retro-car-with-interior> |
| Impact, scrape, chain, tap and handling sounds | Original foley recorded by the author of Fogbound VR. GPL-3.0-or-later, like the rest of our files | |

The artists do not endorse this project. Full licence texts are inside `fogbound-source.zip` under `files/pack/assets` and in the public port, and are copied into the finished app.
