# Fogbound Builder

[Support on Ko-fi](https://ko-fi.com/aveycole) | [Buy Me a Coffee](https://buymeacoffee.com/aveycole)

**Step-by-step guide in other languages:** [Español](https://github.com/AveyCole/fogbound-vr/blob/main/guides/es.md) | [Português](https://github.com/AveyCole/fogbound-vr/blob/main/guides/pt-BR.md) | [Français](https://github.com/AveyCole/fogbound-vr/blob/main/guides/fr.md) | [Deutsch](https://github.com/AveyCole/fogbound-vr/blob/main/guides/de.md) | [Italiano](https://github.com/AveyCole/fogbound-vr/blob/main/guides/it.md) | [Polski](https://github.com/AveyCole/fogbound-vr/blob/main/guides/pl.md) | [Русский](https://github.com/AveyCole/fogbound-vr/blob/main/guides/ru.md) | [日本語](https://github.com/AveyCole/fogbound-vr/blob/main/guides/ja.md) | [한국어](https://github.com/AveyCole/fogbound-vr/blob/main/guides/ko.md) | [简体中文](https://github.com/AveyCole/fogbound-vr/blob/main/guides/zh-CN.md)

Build a VR version of the 1999 PlayStation game for your own Meta Quest, from your own game disc.

This is an unofficial fan project. It is not affiliated with or endorsed by Konami. **This download contains no game files, no game code and no finished app.** You need your own copy of the US release, as a `.bin` file.

**This project is AI-assisted.** The code was written with AI tools (Claude and Codex), directed and play-tested by me. The custom sounds are my own recordings.

**In development, but fully playable.** Expect rough edges and more updates.

**Help wanted:** I am looking for people to help turn the remaining cutscenes into first-person VR scenes, using the game's own characters, places and voices. If you know animation, 3D, VR or how the game works inside, please open an Issue and say hello.

## Before you start

You need:

- Windows 10 or 11 (64-bit), or a Mac.
- About 3 GB of free space.
- Your own unmodified raw image of the US disc, SLUS-00707, as a `.bin` file of 616,494,480 bytes.
- To install by USB: a Quest with developer mode turned on, connected by cable, with USB debugging allowed for this computer.

The step-by-step guide below shows how to do all of this.

**You do not need to install Python, Java or Android Studio.** The compiler and the other tools come with the download. They stay in the builder's own folders and do not change anything else on your computer.

## Step by step: from developer mode to playing

This guide in other languages: [Español](https://github.com/AveyCole/fogbound-vr/blob/main/guides/es.md) | [Português](https://github.com/AveyCole/fogbound-vr/blob/main/guides/pt-BR.md) | [Français](https://github.com/AveyCole/fogbound-vr/blob/main/guides/fr.md) | [Deutsch](https://github.com/AveyCole/fogbound-vr/blob/main/guides/de.md) | [Italiano](https://github.com/AveyCole/fogbound-vr/blob/main/guides/it.md) | [Polski](https://github.com/AveyCole/fogbound-vr/blob/main/guides/pl.md) | [Русский](https://github.com/AveyCole/fogbound-vr/blob/main/guides/ru.md) | [日本語](https://github.com/AveyCole/fogbound-vr/blob/main/guides/ja.md) | [한국어](https://github.com/AveyCole/fogbound-vr/blob/main/guides/ko.md) | [简体中文](https://github.com/AveyCole/fogbound-vr/blob/main/guides/zh-CN.md)

### Turn on developer mode (one time)

1. Sign in with the Meta account you use on your headset and [create a developer organization](https://developers.meta.com/vr/manage/organizations/create/). It is free, and any name works. You must be 18 or older.
2. [Verify your account](https://developers.meta.com/vr/manage/verify/) with a phone number or payment card.
3. In the **Meta Horizon** app on your phone, tap the headset icon, then your headset, then **Headset Settings > Developer Mode**, and switch it on. Meta's own steps are [here](https://developers.meta.com/vr/documentation/native/android/mobile-device-setup/).

### Connect the headset

4. Plug the Quest into your computer with a USB-C cable that carries data, and put it on. When it asks to allow USB debugging, choose **Always allow from this computer**.

### Get the builder

5. Download the newest zip ending in **Windows** or **Mac** from [Releases](https://github.com/AveyCole/fogbound-vr/releases/latest), then extract the whole folder.

### Build and install

6. Open the builder:
   - **Windows:** open **Fogbound Builder.exe**. If Windows warns about an unknown publisher, choose **More info > Run anyway**.
   - **Mac:** open **Terminal** and type `bash` and a space. Drag **Fogbound Builder.command** into the window and press Return.
7. Choose your `.bin` file and a folder for the finished app.
8. Start the build:
   - **Windows:** tick **Install on Quest via USB**, then press **Build and install**.
   - **Mac:** choose **Build and install**.
9. Keep the window open and the headset plugged in until it says it is installed. This can take over half an hour.

### Play

10. On the headset, open your app library, set the filter to **Unknown Sources**, and open **Fogbound XR Local**. The filter may look a little different on your headset.

**If a file picker opens**, select your unmodified US `.bin` from Downloads. You can ignore the `.cue`. If you cancel, select **Choose US disc image** to try again or **Check again** after a transfer. If file selection is unavailable, close the app and use **Build and install** over USB.

You don't need All Files Access or an ADB permission command. Keep your app and its data to protect your saves.

**Updating from an earlier version?** Close Fogbound XR Local and use **Build and install** on the same computer. Version 100 fixes a black screen that could occur when following Cheryl at the beginning.

**Windows does not find the headset?** Check the cable, and look inside the headset for the USB debugging question. If that does not help, try [Meta's USB driver](https://developers.meta.com/vr/downloads/package/oculus-adb-drivers/): unzip it, right-click `android_winusb.inf` and choose **Install**. The Windows 11 PC used for testing works without it.

**Stuck?** [Report a problem here](https://github.com/AveyCole/fogbound-vr/issues).

## Build on Windows

1. Download the newest zip ending in **Windows** from this project's **Releases** page. Extract the whole folder and open **Fogbound Builder.exe**.
2. Choose your disc image and an output folder.
3. Tick **Install on Quest via USB** if your headset is connected.
4. Press **Build APK**, or **Build and install**.

A full build compiles the whole game and can take from several minutes to over half an hour, depending on your PC. Keep the window open. If something goes wrong, **Build log** shows why.

Windows may warn that **Fogbound Builder.exe** comes from an unknown publisher, because it is not signed. Its source is in `ui`. You can also use the command line below and leave the program out.

## Build on a Mac

1. Download the newest zip ending in **Mac** from the **Releases** page and open it to extract the folder.
2. Open **Terminal**. Type `bash`, then a space, drag **Fogbound Builder.command** from the folder into the window and press Return.
3. Choose your disc image and an output folder in the windows that open, then choose **Build APK** or **Build and install**.

macOS may ask whether Terminal can use the folder your disc image is in. Choose **Allow**. Keep the Terminal window open until it says the APK is ready. The Mac stays awake while it builds.

## Your finished app

Only build for yourself. **Do not share the finished APK.** It contains game code and data from your disc.

## Update an existing install

Build with the newer builder on the same computer, because every computer signs with its own key, and install by USB, with **Fogbound XR Local** closed on the headset. It installs over the old version and keeps your saves and your copied disc image. Do not uninstall the old app first: that deletes your saves.

## What the VR version does

- First person, with your head and both hands tracked, a holster, and items, doors and weapons you use by hand.
- Either hand can take the flashlight from your chest: reach for it and squeeze the grip. The other hand stays free for a weapon.
- You can pick up, push, throw or break loose things, and take items from where they lie.
- The opening drive, the crash and the cafe wake-up play around you instead of on a screen. So do the televisions in the mall and the ghost girl. The other films play as films.

Tested on a Quest 2, with the US disc only. The Mac builder is new: it compiles exactly the same game as the Windows one, but a complete build with a real disc has not been reported on a Mac yet.

## What it does

1. Checks that your disc image is the supported version. The image is never uploaded.
2. Unpacks its own build tools, the first time only.
3. Downloads two public source archives from GitHub at fixed versions, about 67 MB, the first time only: [SlickAmogus/sh1pc](https://github.com/SlickAmogus/sh1pc) and [SlickAmogus/PsyCross](https://github.com/SlickAmogus/PsyCross). Nothing in them is run.
4. Combines them with this project's VR code and checks every file.
5. Rebuilds the opening scene, the ghost girl and the map tables from your disc, then compiles the app.
6. Checks that the game library is identical to the tested version. If it is not, the build stops.
7. Signs the app with a key created on your computer.

The tools and the downloaded source are kept in `%LOCALAPPDATA%\Fogbound Builder` on Windows, and in `~/Library/Application Support/Fogbound Builder` on a Mac. You can delete everything there **except the `signing` folder** and any apps you saved in `Builds`. To use another drive, create `local.json` next to the builder:

    {"work": "D:/Fogbound work"}

On Windows the key is kept in `%LOCALAPPDATA%\Fogbound Builder\signing`. On a Mac it is in `~/Library/Application Support/Fogbound Builder/signing`, with its password in your login keychain. Back it up and never share it. Without it, you cannot install updates over your existing app.

Installing by USB adds a separate app named **Fogbound XR Local**, copies your disc image to it and leaves it closed. If a different disc image is already there, it stops without replacing it.

## Command line

On Windows, in the builder's folder:

    runtime\python.exe engine.py --disc "D:\Games\disc.bin" --output "D:\Builds"
    runtime\python.exe engine.py --disc "D:\Games\disc.bin" --check

`--check` only checks the disc. `--install` installs by USB. `--unsigned` tests the whole build without creating or using a signing key.

## Work from the source code

The source code on GitHub does not hold the build tools. To use it without the download from **Releases**, install [Python](https://www.python.org/downloads/) 3.10 or newer and, with [Android Studio](https://developer.android.com/studio), **Android SDK Build-Tools 36.0.0**, **NDK (Side by side) 27.2.12479018** and **Android SDK Platform-Tools**. If they are not in the usual place, name them in `local.json` as `sdk` and `jdk`. `get_tools.py` and `make_tools.py` show how the tools in the download were gathered, unchanged, and `make_shell.py` rebuilds the app's small Java part and compares it with the ready file.

To reproduce the bundled Android launcher byte for byte, use JDK 17, Android SDK Platform 36 and Build-Tools 36.0.0 with `make_shell.py`. The Windows and Mac downloads already include the compiled launcher.

## Licences

The VR code and builder are free software under the GNU GPL, version 3 or later. See `LICENSE` and `NOTICES.md`.

The public port states that it grants no licence for the decompiled game code it contains. This project does not include that code and gives you no rights to it or to the original game. Whether you may use it depends on the law where you live.

## Support
<p align="center">
  <img src="https://raw.githubusercontent.com/AveyCole/AveyCole.github.io/main/assets/cheddar-butt.jpg" width="260" alt="Gray and white cat yawning among dry oak leaves"><br>
  <em>Cheddar Butt</em>
</p>

It's free as always but if you love what I've done here or in even in an otherwise totally unrelated capacity and you want to buy me a coffee or support continued development, it is always immensely appreciated and you can do so at the following links:

<p align="center">
  <a href="https://ko-fi.com/aveycole">Support on Ko-fi</a> | <a href="https://buymeacoffee.com/aveycole">Buy Me a Coffee</a>
</p>
