"""Offline installer, updater and context migration integration."""
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
import tempfile

from bash_test_helper import find_bash
import zipfile

starter = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    top = Path(tmp).resolve()
    target = top / 'project'
    target.mkdir()
    agents = target / 'AGENTS.md'
    original = b'# Custom project policy\nKeep our domain checks.\nRun git bundle create old --all.\n'
    agents.write_bytes(original)
    install = [sys.executable, starter / 'install.py', target]
    assert sp.run(install, capture_output=True).returncode == 0
    assert sp.run(install, capture_output=True).returncode != 0 and agents.read_bytes() == original
    cli = [sys.executable, 'AIFlow/bin/aiflow']

    def git(*args, cwd=target):
        return sp.check_output(['git', *args], cwd=cwd)

    def commit(path):
        git('add', '.', cwd=path)
        git('-c', 'user.name=Example', '-c', 'user.email=example@example.invalid',
            'commit', '-qm', 'fixture', cwd=path)

    git('init', '-qb', 'main')
    commit(target)
    preview = sp.check_output(cli + ['migration-preview'], cwd=target)
    assert b'--- a/AGENTS.md' in preview and b'Keep our domain checks.' in preview
    assert agents.read_bytes() == original
    assert sp.run(cli + ['export'], cwd=target, capture_output=True).returncode != 0
    assert sp.run(cli + ['export', '--full'], cwd=target, capture_output=True).returncode != 0
    agents.write_bytes(original.split(b'Run git')[0])
    output = sp.check_output(cli + ['export'], cwd=target).decode().splitlines()
    path = Path(output[-1])
    try:
        with zipfile.ZipFile(path) as z:
            assert all(not name.endswith(('.bundle', '.patch', '.jsonl')) for name in z.namelist())
            assert b'feature/t-016-delivery-diagnostics' in z.read('AI_CONTEXT.md')
    finally:
        shutil.rmtree(path.parent)

    bash = find_bash()
    if bash:
        source = top / 'starter'
        (source / 'AIFlow').mkdir(parents=True)
        shutil.copytree(starter / 'AIFlow/bin', source / 'AIFlow/bin', ignore=shutil.ignore_patterns('__pycache__'))
        (source / 'AIFlow/bin/VERSION').write_text('v9.9.9-dev\n', encoding='ascii')
        git('init', '-qb', 'main', cwd=source)
        commit(source)
        agents.write_bytes(original)
        command = [bash, 'AIFlow/bin/update-aiflow.sh']
        # Only the local file protocol is enabled; no fallback to GitHub.
        env = dict(os.environ, GIT_ALLOW_PROTOCOL='file', GIT_CONFIG_COUNT='1',
                   GIT_CONFIG_KEY_0=f'url.{source.as_uri()}.insteadOf',
                   GIT_CONFIG_VALUE_0='https://github.com/amin-amani/AIFlow-Starter.git')
        first = sp.run(command, cwd=target, env=env, input=b'y\n', capture_output=True)
        assert first.returncode == 0 and b'Updated.' in first.stdout, first
        assert agents.read_bytes() == original
        commit(target)
        second = sp.run(command, cwd=target, env=env, input=b'', capture_output=True)
        assert second.returncode == 0 and b'Already up to date' in second.stdout, second
        assert agents.read_bytes() == original and not git('status', '--porcelain')
        print('2 offline Bash updater scenarios passed')
    else:
        print('2 Bash updater scenarios skipped (Bash unavailable)')
    print('5 installer/migration/export scenarios passed')
