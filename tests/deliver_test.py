"""Offline integration: real installed CLI, disposable worktree and bare remote."""
import hashlib
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import zipfile

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp) / 'project'
    root.mkdir()
    remote = Path(tmp) / 'remote.git'
    package = Path(tmp) / 'task.zip'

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
            f.write(b'\n## APP-123\n- Status: Review\n')
    patch = git('diff')
    git('restore', '.')
    branch = 'feature/app-123-example'
    meta = dict(task='APP-123', sha256=hashlib.sha256(patch).hexdigest(), base_commit=head,
                base_branch='trunk', recommended_branch=branch)

    def run(answer='yes', success=False, **overrides):
        with zipfile.ZipFile(package, 'w') as z:
            z.writestr('changes.patch', patch)
            z.writestr('manifest.json', json.dumps({**meta, **overrides}))
            z.writestr('REPORT.md', 'review')
            z.writestr('COMMIT_MESSAGE.txt', 'feat: example')
        result = sp.run([sys.executable, 'AIFlow/bin/aiflow', 'deliver', package], cwd=root,
                        input=(answer + '\n').encode(), capture_output=True)
        assert (result.returncode == 0) == success, result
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
    run(success=True)
    assert git('rev-parse', 'HEAD') == git('rev-parse', 'origin/' + branch)
    assert git('log', '-1', '--format=%s').strip() == b'feat: example'
    assert not git('status', '--porcelain')
    print('8 offline guided delivery cases passed')
