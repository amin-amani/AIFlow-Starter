"""Read-only preflight and separate, opt-in publication of reviewed ZIPs."""
import hashlib
import json
import re
import subprocess as sp
import zipfile
import sys
import stat
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory

from contract import Contract, require

LIMIT = 8 * 1024 * 1024
FILES = {'changes.patch', 'COMMIT_MESSAGE.txt', 'REPORT.md', 'manifest.json'}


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


def unique_keys(pairs):
    require(len(dict(pairs)) == len(pairs), 'Duplicate JSON key; keep one value per manifest field')
    return dict(pairs)


def read_package(path, root, step, strict=False):
    step('archive')
    require(path.is_file() and path.stat().st_size <= LIMIT, 'Expected ZIP file up to 8 MiB')
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        require(len(entries) == 4 and set(archive.namelist()) == FILES, 'Unexpected ZIP members')
        require(sum(e.file_size for e in entries) <= LIMIT, 'Expanded ZIP too large')
        for entry in entries:
            require(entry.compress_type in (0, 8) and entry.orig_filename == entry.filename
                    and not entry.flag_bits & 1
                    and stat.S_IFMT(entry.external_attr >> 16) in (0, stat.S_IFREG),
                    'Unsupported ZIP entry')
        data = {name: archive.read(name) for name in FILES}
    for name in ('COMMIT_MESSAGE.txt', 'REPORT.md'):
        require(data[name].decode().strip() and b'\0' not in data[name], 'Empty or invalid ' + name)
    meta = json.loads(data['manifest.json'], object_pairs_hook=unique_keys)
    require(isinstance(meta, dict), 'Expected JSON object')
    task = meta.get('task')
    patch = data['changes.patch']
    require(meta.get('sha256') == hashlib.sha256(patch).hexdigest(), 'Patch hash mismatch')
    step('config')
    contract = Contract(*task_settings(root))
    contract.task(task)
    step('branch')
    contract.branches(meta, task)
    if strict:
        require(all(meta.get(k) for k in ('base_branch', 'base_commit', 'recommended_branch')),
                'Strict ZIP requires base_branch, base_commit and recommended_branch')
    step('base')
    if 'base_commit' in meta:
        sha = meta['base_commit']
        require(isinstance(sha, str) and re.fullmatch(r'(?:[0-9a-f]{40}|[0-9a-f]{64})', sha),
                'Use the full verified base_commit')
        require(sha == git(root, 'rev-parse', '--verify', 'HEAD').decode().strip(),
                'Base commit mismatch; use a clean clone at the pinned commit')
    else:
        print('WARNING: no base commit supplied (legacy validation only)')
    return patch, meta, data['COMMIT_MESSAGE.txt'], contract


def git(root, *args, data=None):
    return sp.check_output(['git', *args], cwd=root, input=data, stderr=sp.PIPE)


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


def inspect(root, patch, task=None, strict=False):
    def git_apply(*args):
        return git(root, 'apply', *args, '-', data=patch)

    git_apply('--check', '--whitespace=error-all')
    stats = git_apply('--numstat', '-z').split(b'\0')[:-1]
    paths = set()
    for record in stats:
        added, removed, raw = record.split(b'\t', 2)
        path = raw.decode()
        name = PurePosixPath(path.lower())
        require(not name.name.startswith('.env') and name.suffix not in ('.pem', '.key', '.p12')
                and name.name not in ('id_rsa', 'id_ed25519'), 'Sensitive path in patch; remove it from the delivery')
        if strict:
            require(name.suffix not in ('.bundle', '.zip', '.tar', '.gz', '.7z', '.log', '.jsonl')
                    and '.git' not in name.parts,
                    'History, archive or log path in patch; keep attachments out of delivery')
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


def strict_inspect(root, patch, meta, contract):
    inspect(root, patch, strict=True)
    # Apply just the two Markdown postimages in scratch storage, not the checkout.
    names = ('AIFlow/TASKS.md', 'AIFlow/HANDOFF.md')
    with TemporaryDirectory(prefix='aiflow-preflight-') as temp:
        scratch = Path(temp).resolve()
        require(root not in scratch.parents, 'Set temporary storage outside the project')
        (scratch / 'AIFlow').mkdir()
        for name in names:
            path = root / name
            require(path.resolve() == path, 'Linked ledger or handoff')
            if path.is_file():
                (scratch / name).write_bytes(path.read_bytes())
        git(scratch, 'apply', *('--include=' + name for name in names), '-', data=patch)
        docs = []
        for name in names:
            path = scratch / name
            require(path.resolve() == path and path.is_file(), 'Missing or linked ledger/handoff postimage')
            docs.append(path.read_text(encoding='utf-8-sig'))
    status = contract.ledger(docs[0], meta['task'])
    contract.handoff(docs[1], meta['task'], status)


def clean_base(root, meta):
    require(Path(git(root, 'rev-parse', '--show-toplevel').decode().strip()).resolve() == root,
            'Run with AIFlow at the repository root')
    require(not git(root, 'status', '--porcelain', '--untracked-files=all'), 'Working tree not clean')
    require(git(root, 'rev-parse', 'HEAD').decode().strip() == meta['base_commit'], 'Base commit changed')


def validate(root, path, command, step):
    if command == 'check-patch':
        step('archive')
        require(path.is_file() and path.stat().st_size <= LIMIT, 'Expected patch up to 8 MiB')
        patch = path.read_bytes()
        step('validation')
        inspect(root, patch)
    else:
        strict = command == 'preflight'
        patch, meta, _, contract = read_package(path, root, step, strict)
        if strict:
            clean_base(root, meta)
        step('validation')
        if strict:
            strict_inspect(root, patch, meta, contract)
        else:
            inspect(root, patch, meta['task'])
    print('PASS: preflight only; review and test before committing')


def deliver(root, path, step, sync_main=False):
    """Publish only a new branch; never reset or retry partial work."""
    def local(*args, data=None):
        return git(root, *args, data=data)

    def checkout():
        clean_base(root, meta)
        require(local('symbolic-ref', '--short', 'HEAD').decode().strip() == base,
                'Start on the declared base branch before delivery')
        require(not local('branch', '--list', branch), 'Local branch already exists')

    if sync_main:
        step('sync-main')
        require(path.is_file() and path.stat().st_size <= LIMIT, 'Expected ZIP file up to 8 MiB')
        require(Path(local('rev-parse', '--show-toplevel').decode().strip()).resolve() == root,
                'Run with AIFlow at the repository root')
        require(not local('status', '--porcelain', '--untracked-files=all'), 'Working tree not clean')
        git_dir = Path(local('rev-parse', '--absolute-git-dir').decode().strip())
        for state in ('MERGE_HEAD', 'CHERRY_PICK_HEAD', 'REVERT_HEAD', 'rebase-merge', 'rebase-apply', 'sequencer'):
            require(not (git_dir / state).exists(), 'Finish the Git operation before syncing main')
        step('git-remote')
        remote = local('remote', 'get-url', '--push', '--all', 'origin')
        require(len(remote.splitlines()) == 1 and remote == local('remote', 'get-url', 'origin'),
                'Expected a single matching origin fetch and push destination')
        step('sync-main')
        local('fetch', '--no-tags', 'origin', 'refs/heads/main')
        target = local('rev-parse', '--verify', 'FETCH_HEAD').decode().strip()
        local('switch', 'main')
        require(not local('status', '--porcelain', '--untracked-files=all'), 'Working tree not clean')
        local('merge', '--ff-only', target)
        require(local('rev-parse', 'HEAD').decode().strip() == target, 'Local main differs from origin/main')
        print(f'Synced main with origin/main ({target[:12]}). A cancellation leaves main checked out.', flush=True)

    patch, meta, message, contract = read_package(path, root, step, strict=True)
    base, sha, branch = (meta[k] for k in ('base_branch', 'base_commit', 'recommended_branch'))
    if sync_main:
        require(base == 'main', 'deliver-main requires a ZIP based on main')
    checkout()
    step('validation')
    strict_inspect(root, patch, meta, contract)
    local('apply', '--index', '--check', '-', data=patch)
    step('git-remote')
    remote = local('remote', 'get-url', '--push', '--all', 'origin')
    require(len(remote.splitlines()) == 1 and remote == local('remote', 'get-url', 'origin'),
            'Expected a single matching origin fetch and push destination')
    ref = 'refs/heads/' + branch
    base_ref = 'refs/heads/' + base
    refs = local('ls-remote', '--heads', 'origin', base_ref, ref).decode().splitlines()
    require(sha + '\t' + base_ref in refs, 'origin base differs from the ZIP')
    require(not any(line.endswith('\t' + ref) for line in refs), 'Remote branch already exists')
    step('prompt-tty' if sys.stdin.isatty() else 'prompt-non-tty')
    print(local('apply', '--stat', '-', data=patch).decode(errors='replace'))
    print('Commit:', ascii(message.decode().strip()))
    answer = input(f'Create {branch} from {base} ({sha[:12]}), apply, commit and push to origin? Type yes: ')
    require(answer == 'yes', 'Cancelled; exact yes is required')
    step('recheck')
    checkout()
    step('switch')
    local('switch', '-c', branch, sha)
    step('apply')
    local('apply', '--index', '-', data=patch)
    local('diff', '--cached', '--check')
    step('commit')
    local('commit', '-F', '-', data=message)
    step('push')
    # Empty lease requires absence even if a competing push won the race.
    local('push', '--no-follow-tags', '-u', '--force-with-lease=' + ref + ':', 'origin', ref + ':' + ref)
    print('Published origin/' + branch + '. Run required checks before merging.')
