"""Restore model sources for this checkout. No installers or third-party code run."""
import argparse
import hashlib
import json
import shutil
import stat
import tarfile
import tempfile
import time
from pathlib import Path, PureWindowsPath
from urllib.request import Request, urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
AGREEMENT = 'https://github.com/FVCOM-GitHub/FVCOM/blob/3f27afed537de0eb2ab15feb5479eb8789cfd1dc/LICENSE.md'


def safe(base, name):
    parts = name.split('/')
    if any(not p or p in ('.', '..') or p.endswith(('.', ' ')) or ':' in p or
           '\\' in p or PureWindowsPath(p).is_reserved() for p in parts):
        raise ValueError('Unsafe path: ' + name)
    target = base.joinpath(*parts)
    if not target.resolve().is_relative_to(ROOT):
        raise ValueError('Path leaves project: ' + name)
    return target


def digest(file):
    h = hashlib.sha256()
    with file.open('rb') as src:
        for chunk in iter(lambda: src.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def write(file, data):
    if file.exists():
        if file.read_bytes() != data:
            raise FileExistsError('Local edits preserved. Move this file to a backup first: ' + str(file))
        return
    file.parent.mkdir(parents=True, exist_ok=True)
    with file.open('xb') as output:
        output.write(data)


def members(z, item):
    infos = z.infolist()
    prefix = infos[0].filename if item['strip_top'] else ''
    if prefix and not infos[0].is_dir():
        raise ValueError('Missing archive root')
    files = []
    for info in infos:
        if info.is_dir():
            continue
        if not info.filename.startswith(prefix) or stat.S_ISLNK(info.external_attr >> 16):
            raise ValueError('Unexpected archive member: ' + info.filename)
        files.append((info.filename[len(prefix):], info))
    if (len(files) != item['files'] or sum(i.file_size for _, i in files) != item['unpacked_bytes']
            or len({name.casefold() for name, _ in files}) != len(files)):
        raise ValueError('Archive inventory mismatch')
    return files


def verify(path, item):
    if item['kind'] == 'file':
        if digest(path) != item['sha256']:
            raise ValueError('SHA-256 mismatch')
        return
    with ZipFile(path) as z:
        if item['commit'] and z.comment.decode() != item['commit']:
            raise ValueError('ZIP commit mismatch')
        files = members(z, item)
        if digest(path) == item['origin_zip_sha256']:
            return
        # GitHub changes the ZIP root name for branch, tag and commit downloads.
        h = hashlib.sha256()
        for name, info in sorted(files):
            h.update(name.encode('utf-8') + b'\0' + hashlib.sha256(z.read(info)).digest())
        if h.hexdigest() != item.get('tree_sha256'):
            raise ValueError('Archive and content SHA-256 mismatch')


def download(item):
    key = item.get('origin_zip_sha256') or item['sha256']
    file = safe(ROOT, '.model-cache/' + key)
    if file.exists():
        verify(file, item)
        return file
    file.parent.mkdir(exist_ok=True)
    for attempt in range(3):
        try:
            with tempfile.TemporaryDirectory(dir=file.parent) as tmp:
                temp = Path(tmp) / 'download'
                headers = {'User-Agent': 'hydro-metals-matlab source restore'}
                try:
                    import requests
                except ImportError:
                    req = Request(item['url'], headers=headers)
                    with urlopen(req, timeout=120) as response, temp.open('xb') as dst:
                        if not response.geturl().startswith('https://'):
                            raise ValueError('Non-HTTPS redirect')
                        shutil.copyfileobj(response, dst, 256 * 1024)
                else:
                    with requests.get(item['url'], headers=headers, stream=True, timeout=(20,120)) as response:
                        response.raise_for_status()
                        if not response.url.startswith('https://'):
                            raise ValueError('Non-HTTPS redirect')
                        with temp.open('xb') as dst:
                            for chunk in response.iter_content(256 * 1024):
                                dst.write(chunk)
                verify(temp, item)
                temp.replace(file)
                return file
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def unpack(file, item):
    dst = safe(ROOT, item['target'])
    if item['kind'] == 'file':
        write(dst, file.read_bytes())
        return
    with ZipFile(file) as z:
        for name, info in members(z, item):
            write(safe(dst, name), z.read(info))
    if item['group'] == 'fvcom':
        # These are archived historical dependencies, not installed packages.
        with ZipFile(file) as z:
            for name, info in members(z, item):
                if not (name.startswith('libs/') and name.endswith('.tgz')):
                    continue
                parent = safe(ROOT, 'fvcom/upstream_libs/' + name[5:-4])
                with z.open(info) as blob, tarfile.open(fileobj=blob, mode='r|gz') as bundle:
                    for member in bundle:
                        if member.isdir():
                            continue
                        if not member.isfile():
                            raise ValueError('Non-file in nested archive')
                        rel = member.name.removeprefix('./')
                        write(safe(parent, rel), bundle.extractfile(member).read())


def main():
    items = json.loads((ROOT / 'models.lock.json').read_text(encoding='utf-8'))
    names = sorted({r['group'] for r in items})
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('groups', nargs='*', help='all or one or more of ' + ', '.join(names))
    parser.add_argument('--list', action='store_true', help='List groups without downloading')
    parser.add_argument('--accept-fvcom-license', action='store_true',
                        help='I have read and accept the FVCOM terms at ' + AGREEMENT)
    args = parser.parse_args()
    if args.list or not args.groups:
        for group in names:
            n = sum(i.get('files', 1) for i in items if i['group'] == group)
            print(f'{group:14} {n:6} files' + ('  requires --accept-fvcom-license' if group == 'fvcom' else ''))
        return 0
    if set(args.groups) - set(names) - {'all'}:
        parser.error('Unknown model. Use --list.')
    if 'fvcom' in args.groups and not args.accept_fvcom_license:
        parser.error('Read and accept the FVCOM agreement before downloading: ' + AGREEMENT)
    selected = set(names if 'all' in args.groups else args.groups)
    if not args.accept_fvcom_license and 'fvcom' in selected:
        print('Skipping FVCOM solver. License: ' + AGREEMENT)
        selected.remove('fvcom')
    failed = []
    for row in items:
        if row['group'] not in selected:
            continue
        print('Restoring', row['url'], flush=True)
        try:
            unpack(download(row), row)
        except Exception as exc:
            print('FAILED:', row['target'], exc, flush=True)
            failed.append(row['group'])
    if 'phreeqc' in selected and 'phreeqc' not in failed:
        stamp = ''.join(Path(r['target']).name + ' = 3.8.6\n' for r in items
                        if r['group'] == 'phreeqc' and r['kind'] == 'file')
        write(safe(ROOT, 'phreeqc/PhreeqcMatlab/libs/.phreeqc_version'), stamp.encode('ascii'))
    if failed:
        print('Incomplete. Retry these groups:', *sorted(set(failed)))
        return 1
    print('Verified and extracted:', *sorted(selected))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
