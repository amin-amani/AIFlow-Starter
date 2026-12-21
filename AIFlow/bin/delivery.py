"""Read-only preflight and separate, opt-in publication of reviewed ZIPs."""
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


def task_settings(root):
    path = root / 'AIFlow' / 'config.json'
    require(path.resolve() == path and not path.is_symlink(), 'Linked AIFlow config')
    try:
        with path.open('rb') as stream:
            raw = stream.read(4097)
    except FileNotFoundError:
        return 'T', 3
    require(len(raw) <= 4096, 'AIFlow config exceeds 4 KiB')
    config = json.loads(raw.decode('utf-8-sig'))
    require(isinstance(config, dict) and set(config) <= {'task_prefix', 'task_digits'},
            'Expected task_prefix and/or task_digits in AIFlow/config.json')
    prefix = config.get('task_prefix', 'T')
    digits = config.get('task_digits', 3)
    require(isinstance(prefix, str) and re.fullmatch('[A-Z][A-Z0-9]{0,15}', prefix),
            'Invalid task_prefix')
    require(type(digits) is int and 1 <= digits <= 12, 'Invalid task_digits')
    return prefix, digits


def check_branches(meta, task):
    if 'base_branch' in meta:
        base = meta['base_branch']
        require(isinstance(base, str) and base and len(base) <= 255 and base.isprintable()
                and base != 'HEAD' and not base.startswith(('-', 'refs/'))
                and sp.run(['git', 'check-ref-format', 'refs/heads/' + base]).returncode == 0,
                'Invalid base_branch')
    if 'recommended_branch' in meta:
        name = meta['recommended_branch']
        pattern = rf'[a-z][a-z0-9]*/{task.lower()}-[a-z0-9]+(?:-[a-z0-9]+)*'
        require(isinstance(name, str) and len(name) <= 255 and re.fullmatch(pattern, name),
                'Invalid recommended_branch for ' + task)
        require(name != meta.get('base_branch'), 'Recommended branch equals base branch')


def read_package(path, root):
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
    prefix, digits = task_settings(root)
    pattern = rf'{prefix}-[0-9]{{{digits},}}'
    require(isinstance(task, str) and re.fullmatch(pattern, task), 'Invalid task; expected ' + pattern)
    check_branches(meta, task)
    patch = data['changes.patch']
    require(meta.get('sha256') == hashlib.sha256(patch).hexdigest(), 'Patch hash mismatch')
    if 'base_commit' in meta:
        head = sp.check_output(['git', 'rev-parse', '--verify', 'HEAD'], cwd=root)
        require(meta['base_commit'] == head.decode().strip(), 'Base commit mismatch')
    else:
        print('WARNING: no base commit supplied')
    return patch, meta, data['COMMIT_MESSAGE.txt']


def package(path, root):
    patch, meta, _ = read_package(path, root)
    return patch, meta['task']


def review_section(hunk, token):
    # Git may reuse an unchanged status as context under a newly added heading.
    active = False
    for line in hunk.splitlines():
        if not line.startswith((b'+', b' ')):
            continue
        text = line[1:]
        if text.startswith(b'## '):
            active = bool(token.match(text[3:]))
        elif active and re.fullmatch(rb'(?:- )?Status: (Review|Blocked)', text):
            return True
    return False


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
        if path.startswith(('AIFlow/bin/', '.github/')) or path in ('AGENTS.md', 'install.py', 'AIFlow/config.json'):
            print('REVIEW protected path:', repr(path))
        if added.isdigit() and int(added):
            paths.add(path)
    require(stats, 'No changes')
    for file in ('TASKS.md', 'HANDOFF.md'):
        path = 'AIFlow/' + file
        require(path in paths, 'Missing additions to ' + path)
        if task:
            chunks = re.split(rb'(?m)^diff --git ', patch)[1:]
            hunks = [hunk for chunk in chunks if chunk.startswith(f'a/{path} b/{path}\n'.encode())
                     for hunk in re.split(rb'(?m)^@@ [^\n]*\n', chunk)[1:]]
            token = re.compile(rb'\b' + task.encode() + rb'\b')
            require(any(token.search(line) for hunk in hunks for line in hunk.splitlines()
                        if line.startswith(b'+')), 'Missing task in ' + path)
            if file == 'TASKS.md':
                require(any(review_section(hunk, token) for hunk in hunks),
                        'Expected Review or Blocked status under the task heading')


def validate(root, path, zipped):
    try:
        require(path.is_file() and path.stat().st_size <= LIMIT, 'Expected file up to 8 MiB')
        patch, task = package(path, root) if zipped else (path.read_bytes(), None)
        inspect(root, patch, task)
    except (OSError, ValueError, RuntimeError, RecursionError, zipfile.BadZipFile, zlib.error, sp.CalledProcessError) as exc:
        raise SystemExit('FAIL: ' + str(exc)) from None
    print('PASS: preflight only; review and test before committing')


def deliver(root, path):
    """Publish only a new branch; never reset or retry partial work."""
    def git(*args, data=None):
        return sp.check_output(['git', *args], cwd=root, input=data)

    def checkout():
        require(not git('status', '--porcelain', '--untracked-files=all'), 'Working tree not clean')
        require(git('symbolic-ref', '--short', 'HEAD').decode().strip() == base,
                'Start on the declared base branch: ' + base)
        require(git('rev-parse', 'HEAD').decode().strip() == sha, 'Base commit changed')
        require(not git('branch', '--list', branch), 'Local branch already exists')

    try:
        require(path.is_file() and path.stat().st_size <= LIMIT, 'Expected ZIP up to 8 MiB')
        patch, meta, message = read_package(path, root)
        base, sha, branch = (meta.get(k) for k in ('base_branch', 'base_commit', 'recommended_branch'))
        require(base and sha and branch, 'deliver requires base_branch, base_commit and recommended_branch')
        require(not git('rev-parse', '--show-prefix').strip(), 'Run with AIFlow at the repository root')
        checkout()
        inspect(root, patch, meta['task'])
        git('apply', '--index', '--check', '-', data=patch)
        remote = git('remote', 'get-url', '--push', '--all', 'origin')
        require(len(remote.splitlines()) == 1 and remote == git('remote', 'get-url', 'origin'),
                'Expected a single matching origin fetch and push destination')
        ref = 'refs/heads/' + branch
        base_ref = 'refs/heads/' + base
        refs = git('ls-remote', '--heads', 'origin', base_ref, ref).decode().splitlines()
        require(sha + '\t' + base_ref in refs, 'origin base differs from the ZIP')
        require(not any(line.endswith('\t' + ref) for line in refs), 'Remote branch already exists')
        print(git('apply', '--stat', '-', data=patch).decode(errors='replace'))
        print('Commit:', ascii(message.decode().strip()))
        answer = input(f'Create {branch} from {base} ({sha[:12]}), apply, commit and push to origin? Type yes: ')
        require(answer == 'yes', 'Cancelled')
        checkout()
        git('switch', '-c', branch, sha)
        git('apply', '--index', '-', data=patch)
        git('diff', '--cached', '--check')
        git('commit', '-F', '-', data=message)
        # Empty lease requires absence even if a competing push won the race.
        git('push', '--no-follow-tags', '-u', '--force-with-lease=' + ref + ':', 'origin', ref + ':' + ref)
        print('Published origin/' + branch + '. Run required checks before merging.')
    except (EOFError, OSError, ValueError, RuntimeError, RecursionError, zipfile.BadZipFile,
            zlib.error, sp.CalledProcessError) as exc:
        raise SystemExit(f'FAIL: {exc}. Check git status before retrying.') from None
