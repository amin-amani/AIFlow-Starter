"""Offline integration: real installed CLI, disposable worktree and bare remote."""
import hashlib
import json
import os
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import zipfile

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp) / 'project space-é'
    root.mkdir()
    remote = Path(tmp) / 'remote.git'
    package = Path(tmp) / 'task space-é.zip'
    state = Path(tmp) / 'private state'
    env = dict(os.environ, XDG_STATE_HOME=str(state), LOCALAPPDATA=str(state))
    logs = state / 'aiflow-diagnostics'

    def git(*args):
        return sp.check_output(['git', *args], cwd=root)

    git('init', '-q', '-b', 'trunk')
    git('config', 'user.name', 'Test')
    git('config', 'user.email', 'test@example.invalid')
    git('config', 'core.autocrlf', 'false')
    git('init', '--bare', '-q', str(remote))
    git('remote', 'add', 'origin', str(remote))
    sp.check_call([sys.executable, Path(__file__).resolve().parents[1] / 'install.py', root])
    (root / 'AIFlow/config.json').write_text('{"task_prefix":"APP"}')
    git('add', '.')
    git('commit', '-qm', 'base')
    git('push', '-q', 'origin', 'trunk')
    head = git('rev-parse', 'HEAD').decode().strip()
    for name in ('TASKS.md', 'HANDOFF.md'):
        with (root / 'AIFlow' / name).open('ab') as f:
            f.write(b'\n## APP-123\n- Status: Review\n' if name == 'TASKS.md'
                    else b'\nTask: APP-123\nStatus: Review\n')
    patch = git('diff')
    git('restore', '.')
    branch = 'feature/app-123-example'
    meta = dict(task='APP-123', sha256=hashlib.sha256(patch).hexdigest(), base_commit=head,
                base_branch='trunk', recommended_branch=branch)

    def prepare(body=patch, **overrides):
        with zipfile.ZipFile(package, 'w') as z:
            z.writestr('changes.patch', body)
            z.writestr('manifest.json', json.dumps({**meta, 'sha256': hashlib.sha256(body).hexdigest(), **overrides}))
            z.writestr('REPORT.md', 'review')
            z.writestr('COMMIT_MESSAGE.txt', 'feat: example')
    def cli(command, *args, stdin=b'', environment=env):
        return sp.run([sys.executable, 'AIFlow/bin/aiflow', command, *args], cwd=root,
                      input=stdin, capture_output=True, env=environment)

    def record(result):
        paths = [line.partition(b': ')[2] for line in result.stderr.splitlines()
                 if line.startswith(b'Diagnostics: ')]
        assert len(paths) == 2 and paths[0] == paths[1], result
        path = Path(os.fsdecode(paths[0]))
        assert path.parent.resolve() == logs.resolve() and path.stat().st_size < 16384
        if os.name != 'nt':
            assert path.stat().st_mode & 0o077 == 0
        raw = path.read_text(encoding='utf-8')
        for forbidden in ('example.invalid', 'secret-marker', 'feat: example', str(root), str(package)):
            assert forbidden not in raw, raw
        end = json.loads(raw.splitlines()[-1])
        assert end['exit_status'] == result.returncode and end['run_id'] == path.stem, end
        return end

    def run(answer='yes', success=False, **overrides):
        prepare(**overrides)
        result = cli('deliver', package, stdin=(answer + '\n').encode())
        assert (result.returncode == 0) == success, result
        record(result)
        if not success:
            assert git('branch', '--show-current').strip() == b'trunk'
            assert git('rev-parse', 'HEAD').decode().strip() == head

    run('no')
    run(base_commit='0' * 40)
    run(base_branch='other')
    run(sha256='bad')
    dirty = root / 'untracked'
    dirty.touch()
    run()
    dirty.unlink()
    git('branch', branch)
    run()
    git('branch', '-d', branch)
    git('push', '-q', 'origin', 'HEAD:refs/heads/' + branch)
    run()
    git('push', '-q', 'origin', '--delete', branch)
    prepare()
    if os.name != 'nt':
        alias = Path(tmp) / 'state alias'
        alias.symlink_to(state, target_is_directory=True)
        aliased = dict(env, XDG_STATE_HOME=str(alias))
        assert record(cli('deliver', environment=aliased))['stage'] == 'parsing'
        linked_parent = Path(tmp) / 'linked state'
        linked_parent.mkdir()
        (linked_parent / 'aiflow-diagnostics').symlink_to(logs, target_is_directory=True)
        assert b'diagnostics unavailable' in cli('deliver', environment=dict(env, XDG_STATE_HOME=str(linked_parent))).stderr
        inside = Path(tmp) / 'project alias'
        inside.symlink_to(root, target_is_directory=True)
        assert b'diagnostics unavailable' in cli('deliver', environment=dict(env, XDG_STATE_HOME=str(inside))).stderr
        assert not (root / 'aiflow-diagnostics').exists()
        print('3 POSIX state alias and link regression cases passed')
    assert record(cli('deliver'))['stage'] == 'parsing'
    assert 'EOF' in record(cli('deliver', package))['cause']
    bash = None
    candidates = []
    if os.name == 'nt':
        git = shutil.which('git')
        if git:
            git_root = Path(git).resolve().parent.parent
            candidates.append(git_root / 'bin/bash.exe')
        for name in ('ProgramFiles', 'ProgramW6432'):
            directory = os.environ.get(name)
            if directory:
                candidates.append(Path(directory) / 'Git/bin/bash.exe')
    candidates.append(Path(shutil.which('bash')) if shutil.which('bash') else None)
    for candidate in candidates:
        if candidate is None:
            continue
        candidate = str(candidate)
        try:
            probe = sp.run([candidate, '--noprofile', '--norc', '-c', 'exit 0'],
                           capture_output=True)
        except OSError:
            continue
        if probe.returncode == 0:
            bash = candidate
            break
    if bash:
        wrapper = [bash, str(root / 'AIFlow/bin/deliver'), str(package)]
        result = sp.run(wrapper, cwd=Path(tmp), env=env, input=b'no\n', capture_output=True)
        assert record(result)['cause'] == 'Cancelled; exact yes is required'
        assert git('branch', '--show-current').strip() == b'trunk'
        assert git('rev-parse', 'HEAD').decode().strip() == head
        assert not git('status', '--porcelain')
        print('1 Bash entry point scenario passed')
    else:
        print('1 Bash entry point scenario skipped (Bash unavailable)')
    assert record(cli('preflight', package))['exit_status'] == 0
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(lambda _: record(cli('preflight', package)), range(3)))
    assert len({item['run_id'] for item in results}) == 3
    blocker = Path(tmp) / 'not-directory'
    blocker.touch()
    broken = dict(env, XDG_STATE_HOME=str(blocker), LOCALAPPDATA=str(blocker))
    result = cli('deliver', package, stdin=b'yes\n', environment=broken)
    assert result.returncode and b'diagnostics unavailable' in result.stderr
    assert git('branch', '--show-current').strip() == b'trunk'

    for body, overrides, cause in [
        (patch, dict(task='APP-123-B'), 'Invalid task'),
        (patch, dict(recommended_branch='feature/app-123b-example'), 'Invalid recommended_branch'),
        (patch.replace(b'+## APP-123', b'+## APP-123-B'), {}, 'Invalid ledger heading'),
        (patch.replace(b'+- Status: Review', b'+- Status: Review (phase B)'), {}, 'exactly one Status'),
        (patch.replace(b'+Task: APP-123', b'+Task: APP-124'), {}, 'Handoff must contain'),
    ]:
        prepare(body, **overrides)
        outcome = record(cli('preflight', package))
        assert outcome['exit_status'] == 1 and cause in outcome['cause'], outcome
    # Use Git to form the duplicate-heading patch rather than editing hunk counts.
    ledger = root / 'AIFlow/TASKS.md'
    sp.run(['git', 'apply', '-'], input=patch, cwd=root, check=True)
    with ledger.open('ab') as stream:
        stream.write(b'\n## APP-123-B phase B\nStatus: Review\n')
    prepare(git('diff'))
    git('restore', '.')
    assert 'duplicate/phase' in record(cli('preflight', package))['cause']
    prepare(patch.replace(b'+Task: APP-123', b'+legacy APP-123'), base_branch='trunk')
    assert cli('validate', package).returncode == 0
    assert record(cli('deliver', package))['exit_status'] == 1

    git('remote', 'set-url', 'origin', str(Path(tmp) / 'secret-marker'))
    prepare()
    outcome = record(cli('deliver', package))
    assert outcome['stage'] == 'git-remote' and outcome['exit_status'] == 1
    git('remote', 'set-url', 'origin', str(remote))
    git('config', 'user.email', 'test@example.invalid')
    hooks = root / '.git/hooks'
    hooks.mkdir(exist_ok=True)
    hook = hooks / 'pre-commit'
    hook.write_bytes(b'#!/bin/sh\necho secret-marker >&2\nexit 1\n')
    hook.chmod(0o755)
    outcome = record(cli('deliver', package, stdin=b'yes\n'))
    assert outcome['stage'] == 'commit' and outcome['partial_state_possible']
    assert git('branch', '--show-current').strip() == branch.encode()
    # Cleanup only the disposable fixture, not behavior of the CLI.
    hook.unlink()
    git('restore', '--staged', '--worktree', '.')
    git('switch', 'trunk')
    git('branch', '-D', branch)
    run(success=True)
    assert git('rev-parse', 'HEAD') == git('rev-parse', 'origin/' + branch)
    assert git('log', '-1', '--format=%s').strip() == b'feat: example'
    assert not git('status', '--porcelain')
    print('8 original delivery cases plus 17 diagnostics/strict-path checks passed')
