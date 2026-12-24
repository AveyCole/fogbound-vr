"""Fetch the public source at fixed versions and combine it with this project's own files.

No decompiled game file is included in this download. The player's PC fetches the public files, and
fogbound-source.zip says how to combine them: which public file to use, which line ranges to keep, and
the lines this project adds. Every result is checked against a fixed SHA-256 before it is used.
"""
import hashlib
import json
from pathlib import Path
import urllib.request
import zipfile

PUBLIC = (
    ('Silent Hill PC Port', 'SlickAmogus/sh1pc', '811d12118903c246fe2f3dec171109ffd3cefa70', ''),
    ('PsyCross', 'SlickAmogus/PsyCross', 'e85df337f7f7b611b20d7a03667b5d408d5e1945', 'pc_port/PsyCross/'),
)
LIMIT = 200 * 1024 * 1024
EOL = {
    'raw': lambda d: d,
    'lf': lambda d: d.replace(b'\r\n', b'\n'),
    'crlf': lambda d: d.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n'),
}


def require(ok, why):
    if not ok:
        raise RuntimeError(why)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def archive_name(repo, commit):
    return repo.split('/')[1] + '-' + commit[:8] + '.zip'


def intact(path):
    try:
        with zipfile.ZipFile(path) as z:
            return bool(z.namelist()) and z.testzip() is None
    except (OSError, zipfile.BadZipFile, EOFError):
        return False


def fetch(folder, report, opener=urllib.request.urlopen):
    """Return the public archives, downloading any that are missing. Nothing in them is ever run."""
    folder.mkdir(parents=True, exist_ok=True)
    result = []
    for title, repo, commit, prefix in PUBLIC:
        target = folder / archive_name(repo, commit)
        if not (target.is_file() and intact(target)):
            url = f'https://codeload.github.com/{repo}/zip/{commit}'
            report(f'Downloading public source: {title}')
            part = target.with_suffix('.part')
            try:
                request = urllib.request.Request(url, headers={'User-Agent': 'source-downloader'})
                with opener(request, timeout=60) as reply, part.open('wb') as out:
                    size = 0
                    for block in iter(lambda: reply.read(1 << 20), b''):
                        size += len(block)
                        require(size <= LIMIT, 'The public source download is larger than expected.')
                        out.write(block)
                        if size % (8 << 20) < len(block):
                            report(f'Downloading public source: {title}, {size >> 20} MB')
            except OSError as e:
                raise RuntimeError(f'Could not download {title} from GitHub. Check your connection and try again. ({e})')
            require(intact(part), f'The {title} download is incomplete. Try again.')
            part.replace(target)
        result.append((target, prefix))
    return result


def read_public(archives, wanted):
    """Only the listed files are read from the archives."""
    found = {}
    for path, prefix in archives:
        with zipfile.ZipFile(path) as z:
            for name in z.namelist():
                key = prefix + name.partition('/')[2]
                if key in wanted and not name.endswith('/'):
                    require(key not in found, 'Duplicate public file: ' + key)
                    found[key] = z.read(name)
    missing = sorted(wanted - found.keys())
    require(not missing, 'The public source has changed. Missing: ' + ', '.join(missing[:3]))
    return found


def combine(base, steps):
    lines = base.splitlines(True)
    out = []
    end = 0
    for step in steps:
        if isinstance(step, str):
            out.append(step.encode('utf-8', 'surrogateescape'))
        elif isinstance(step, dict):  # Repeat part of the public file here instead of shipping a copy of it.
            first, last = step['copy']
            require(0 <= first < last <= len(base), 'Invalid copy range')
            out.append(base[first:last])
        else:
            first, last = step
            require(end <= first < last <= len(lines), 'Invalid line range')
            out.extend(lines[first:last])
            end = last
    return b''.join(out)


# Names Windows keeps for devices, whatever follows the first dot. (Python 3.15 no longer has its own list.)
DEVICES = {'CON', 'PRN', 'AUX', 'NUL', 'CONIN$', 'CONOUT$'} | {a + b for a in ('COM', 'LPT') for b in '0123456789\u00b9\u00b2\u00b3'}


def reserved(part):
    return part.split('.')[0].rstrip(' ').upper() in DEVICES


def safe(names):
    seen = set()
    for name in names:
        parts = name.split('/')
        require(name.casefold() not in seen and not any(c in name for c in '\\:*?"<>|') and
                all(p and not p.endswith((' ', '.')) and not reserved(p)
                    and all(ord(c) >= 32 for c in p) for p in parts), 'Unsafe path in the source package.')
        seen.add(name.casefold())


def assemble(package, expected, archives, dest):
    """Write the complete source tree to a new folder. Any mismatch stops the build."""
    require(package.is_file() and digest(package.read_bytes()) == expected,
            'fogbound-source.zip is missing or changed. Download the builder again.')
    with zipfile.ZipFile(package) as z:
        manifest = json.loads(z.read('manifest.json'))
        require(manifest['format'] == 1, 'Unknown source package.')
        files = manifest['files']
        safe(files)
        public = read_public(archives, {e['path'] for e in files.values() if e['kind'] in ('public', 'changed')})
        dest.mkdir()
        for name, entry in files.items():
            kind = entry['kind']
            if kind == 'own':
                data = z.read('files/' + entry.get('same_as', name))
            else:
                require(kind in ('public', 'changed'), 'Unknown source entry.')
                data = EOL[entry['eol']](public[entry['path']])
                if kind == 'changed':
                    data = combine(data, entry['steps'])
            require(digest(data) == entry['sha256'], 'Source check failed for ' + name)
            target = dest / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
    return len(files)
