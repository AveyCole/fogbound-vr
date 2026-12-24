"""The Mac front end: asks for the disc image and folder, then shows the build in this window."""
from pathlib import Path
import os
import subprocess
import sys

import engine


def ask(script):
    """Run one system dialog. Returns None if it was cancelled."""
    done = subprocess.run(['/usr/bin/osascript', '-e', script], capture_output=True, text=True)
    return done.stdout.rstrip('\n') if done.returncode == 0 else None


def main():
    print('Fogbound Builder. Unofficial. Build your own Quest app from your own game disc.\n')
    try:
        engine.tools()
    except Exception as e:
        print(e, file=sys.stderr)
        return 1
    print('Choose your US PlayStation disc image (.bin) in the window that opens.')
    disc = ask('POSIX path of (choose file with prompt "Choose your US PlayStation disc image (.bin)")')
    if not disc:
        return print('Nothing was chosen. No build was started.')
    output = ask('POSIX path of (choose folder with prompt "Choose where to save your APK")')
    if not output:
        return print('No folder was chosen. No build was started.')
    choice = ask('button returned of (display dialog "The first build downloads public source code from GitHub, about 67 MB. '
                 'Your disc is never uploaded." & return & return & "Build and install copies the disc into a separate app on a Quest '
                 'connected by USB, leaves it closed and leaves your saves untouched." with title "Fogbound Builder" '
                 'buttons {"Cancel", "Build and install", "Build APK"} default button "Build APK" cancel button "Cancel")')
    if not choice:
        return print('Cancelled. No build was started.')
    # Keep the Mac awake for as long as this build runs.
    subprocess.Popen(['/usr/bin/caffeinate', '-i', '-w', str(os.getpid())])
    engine.progress = lambda n, text: print(f'{n:3d}%  {text}', flush=True)
    print('Building. Keep this window open. It can take several minutes or more.\n')
    try:
        engine.build(Path(disc).resolve(), Path(output).resolve(), choice == 'Build and install')
    except Exception as e:
        print('\nBuild stopped: ' + str(e), file=sys.stderr, flush=True)
        return 1
    subprocess.run(['/usr/bin/open', output])


if __name__ == '__main__':
    sys.exit(main() or 0)
