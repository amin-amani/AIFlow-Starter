"""Read-only checks for AIFlow deliveries."""
import hashlib
import json
import re
import subprocess as sp
import zipfile
import zlib
from pathlib import PurePosixPath

LIMIT = 8 * 1024 * 1024
FILES = {'changes.patch', 'COMMIT_MESSAGE.txt', 'REPORT.md', 'manifest.json'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def package(path, root):
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        require(len(entries) == 4 and set(archive.namelist()) == FILES, 'Unexpected ZIP members')
        require(sum(e.file_size for e in entries) <= LIMIT, 'Expanded ZIP too large')
        for entry in entries:
            require(entry.compress_type in (0, 8) and entry.orig_filename == entry.filename,
                    'Unsupported ZIP entry')
        data = {name: archive.read(name) for name in FILES}
    for name in ('COMMIT_MESSAGE.txt', 'REPORT.md'):
        require(data[name].decode().strip(), 'Empty ' + name)
    meta = json.loads(data['manifest.json'])
    require(isinstance(meta, dict), 'Expected JSON object')
    task = meta.get('task')
    require(isinstance(task, str) and re.fullmatch(r'T-\d{3,}', task), 'Invalid task')
    patch = data['changes.patch']
    require(meta.get('sha256') == hashlib.sha256(patch).hexdigest(), 'Patch hash mismatch')
    if 'base_commit' in meta:
        head = sp.check_output(['git', 'rev-parse', '--verify', 'HEAD'], cwd=root)
        require(meta['base_commit'] == head.decode().strip(), 'Base commit mismatch')
    else:
        print('WARNING: no base commit supplied')
    return patch, task


def inspect(root, patch, task=None):
    def git_apply(*args):
        return sp.check_output(['git', 'apply', *args, '-'], input=patch, cwd=root)

    git_apply('--check', '--whitespace=error-all')
    stats = git_apply('--numstat', '-z').split(b'\0')[:-1]
    paths = set()
    for record in stats:
        added, removed, raw = record.split(b'\t', 2)
        path = raw.decode()
        name = PurePosixPath(path.lower())
        require(not name.name.startswith('.env') and name.suffix not in ('.pem', '.key', '.p12')
                and name.name not in ('id_rsa', 'id_ed25519'), 'Sensitive path: ' + repr(path))
        if path.startswith(('AIFlow/bin/', '.github/')) or path in ('AGENTS.md', 'install.py'):
            print('REVIEW protected path:', repr(path))
        if added.isdigit() and int(added):
            paths.add(path)
    require(stats, 'No changes')
    for file in ('TASKS.md', 'HANDOFF.md'):
        path = 'AIFlow/' + file
        require(path in paths, 'Missing additions to ' + path)
        if task:
            chunks = re.split(rb'(?m)^diff --git ', patch)[1:]
            lines = [line[1:] for chunk in chunks if chunk.startswith(f'a/{path} b/{path}\n'.encode())
                     for line in chunk.splitlines() if line.startswith(b'+')]
            require(re.search(rb'\b' + task.encode() + rb'\b', b'\n'.join(lines)), 'Missing task in ' + path)
            if file == 'TASKS.md':
                require(any(line in (b'- Status: Review', b'- Status: Blocked') for line in lines),
                        'Expected Review or Blocked status')


def validate(root, path, zipped):
    try:
        require(path.is_file() and path.stat().st_size <= LIMIT, 'Expected file up to 8 MiB')
        patch, task = package(path, root) if zipped else (path.read_bytes(), None)
        inspect(root, patch, task)
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile, zlib.error, sp.CalledProcessError) as exc:
        raise SystemExit('FAIL: ' + str(exc)) from None
    print('PASS: preflight only; review and test before committing')
