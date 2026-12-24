"""What differs between Windows and macOS: folders, tool names, and where the signing password is kept."""
import ctypes as ct
import os
from pathlib import Path
import secrets
import subprocess
import sys
import urllib.request

WINDOWS = os.name == 'nt'
MAC = sys.platform == 'darwin'
EXE = '.exe' if WINDOWS else ''
NDK_HOST = 'windows-x86_64' if WINDOWS else 'darwin-x86_64' if MAC else 'linux-x86_64'
QUIET = dict(creationflags=subprocess.CREATE_NO_WINDOW) if WINDOWS else {}
SERVICE = 'Fogbound Builder signing key'
if WINDOWS:
    LOCAL = Path(os.environ['LOCALAPPDATA']) / 'Fogbound Builder'
    LOCK = 'identity.dpapi'
else:
    LOCAL = Path.home() / ('Library/Application Support' if MAC else '.local/share') / 'Fogbound Builder'
    LOCK = 'identity.keychain'


def sdk_folder():
    return LOCAL.parent / 'Android/Sdk' if WINDOWS else Path.home() / ('Library/Android/sdk' if MAC else 'Android/Sdk')


def studio_java():
    if WINDOWS:
        return Path(os.getenv('ProgramFiles') or 'C:/Program Files') / 'Android/Android Studio/jbr'
    return Path('/Applications/Android Studio.app/Contents/jbr/Contents/Home')


def opener():
    """Downloads use the system's own list of trusted certificates. Python for macOS does not come with one."""
    if not MAC:
        return urllib.request.urlopen
    import functools
    import ssl
    system = '/etc/ssl/cert.pem'
    trusted = ssl.create_default_context(cafile=system if os.path.isfile(system) else None)
    return functools.partial(urllib.request.urlopen, context=trusted)


class Blob(ct.Structure):
    _fields_ = [('size', ct.c_uint32), ('buf', ct.c_void_p)]


def _dpapi(value, encrypt):
    src = ct.create_string_buffer(value)
    dst = Blob()
    fn = ct.windll.crypt32.CryptProtectData if encrypt else ct.windll.crypt32.CryptUnprotectData
    if not fn(ct.byref(Blob(len(value), ct.addressof(src))), None, None, None, None, 1, ct.byref(dst)):
        raise RuntimeError('Windows could not access your local signing identity.')
    try:
        return ct.string_at(dst.buf, dst.size)
    finally:
        ct.windll.kernel32.LocalFree(ct.c_void_p(dst.buf))


def _security(*args, text=None):
    done = subprocess.run(['/usr/bin/security', *args], input=text, capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError('macOS Keychain could not access your local signing identity. Unlock your login keychain and try again.')
    return done.stdout


def keep_password(secret):
    """Store the key's password for this user only. Returns what goes in the lock file beside the key."""
    if WINDOWS:
        return _dpapi(secret.encode(), True)
    if not MAC:
        raise RuntimeError('Signing is only available on Windows and macOS.')
    account = 'key-' + secrets.token_hex(8)
    # Typed to the tool rather than put on its command line, where other programs could read it.
    _security('-i', text=f'add-generic-password -a "{account}" -s "{SERVICE}" -w "{secret}"\n')
    if read_password(account.encode()) != secret:
        raise RuntimeError('macOS Keychain did not keep the signing password.')
    return account.encode()


def read_password(lock):
    if WINDOWS:
        return _dpapi(lock, False).decode()
    return _security('find-generic-password', '-a', lock.decode(), '-s', SERVICE, '-w').rstrip('\n')
