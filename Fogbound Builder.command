#!/bin/bash
# Opens the builder on a Mac. In Terminal: type  bash  and a space, drag this file in, press Return.
cd "$(dirname "$0")" || exit 1
export PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1
stop() { echo "$1"; exit 1; }
pack="python-$(uname -m).tar.gz"
if [ -f "$pack" ]; then
  # The download brings its own Python. It is checked, then unpacked once into the builder's own folder.
  line="$(grep " $pack\$" python.sha256)" || stop "This download is incomplete. Download the builder again."
  home="$HOME/Library/Application Support/Fogbound Builder"
  own="$home/python-${line:0:12}"
  if [ ! -x "$own/bin/python3" ]; then
    echo "Preparing the builder, the first time only."
    echo "$line" | shasum -a 256 -c - >/dev/null 2>&1 || stop "$pack is damaged. Download the builder again."
    mkdir -p "$home" && new="$(mktemp -d "$home/python-new-XXXXXX")" || stop "Could not write to $home"
    tar -xzf "$pack" -C "$new" && mv "$new/python" "$own" || stop "Could not unpack $pack"
    rmdir "$new"
  fi
  exec "$own/bin/python3" mac.py "$@"
fi
# From the source code, without that file: use the Python that is installed.
good() { [ -x "$1" ] && "$1" -c 'import sys;sys.exit(sys.version_info<(3,10))' 2>/dev/null; }
for py in /Library/Frameworks/Python.framework/Versions/Current/bin/python3 /opt/homebrew/bin/python3 /usr/local/bin/python3 $(type -ap python3 | grep -v '^/usr/bin/'); do
  if good "$py"; then exec "$py" mac.py "$@"; fi
done
stop "Python 3.10 or newer is needed to work from the source code. The complete download on the Releases page brings its own."
