#!/bin/bash
# Opens the builder on a Mac. In Terminal: type  bash  and a space, drag this file in, press Return.
cd "$(dirname "$0")" || exit 1
export PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1
good() { [ -x "$1" ] && "$1" -c 'import sys;sys.exit(sys.version_info<(3,10))' 2>/dev/null; }
for py in /Library/Frameworks/Python.framework/Versions/Current/bin/python3 /opt/homebrew/bin/python3 /usr/local/bin/python3 $(type -ap python3 | grep -v '^/usr/bin/'); do
  if good "$py"; then exec "$py" mac.py "$@"; fi
done
echo "Python 3.10 or newer is needed. Get it from https://www.python.org/downloads/macos/ and open this again."
exit 1
