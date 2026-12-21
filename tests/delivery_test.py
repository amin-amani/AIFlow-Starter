import hashlib
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import zipfile

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    sp.run(['git', 'init', '-q'], cwd=root, check=True)
    sp.run([sys.executable, Path(__file__).resolve().parents[1] / 'install.py', root], check=True)
    cli = [sys.executable, 'AIFlow/bin/aiflow']
    sp.run(['git', 'add', '.'], cwd=root, check=True)
    for name in ('TASKS.md', 'HANDOFF.md'):
        with (root / 'AIFlow' / name).open('a') as out:
            out.write('\n## T-001\n- Status: Review\n')
    patch = sp.check_output(['git', 'diff'], cwd=root)
    sp.run(['git', 'restore', '.'], cwd=root, check=True)
    path = root / 'input'

    def check(command, expected):
        result = sp.run(cli + [command, 'input'], cwd=root, capture_output=True)
        assert result.returncode == expected, result
        assert (b'PASS:' in result.stdout if not expected else b'FAIL:' in result.stderr), result
        sp.run(['git', 'diff', '--exit-code'], cwd=root, check=True)

    for data, expected in [(patch, 0), (b'bad', 1), (patch.split(b'diff --git')[0] +
                            b'diff --git' + patch.split(b'diff --git')[1], 1)]:
        path.write_bytes(data)
        check('check-patch', expected)
    digest = hashlib.sha256(patch).hexdigest()
    for task, sha, extra, expected in [('T-001', digest, False, 0), ('T-002', digest, False, 1),
                                       ('T-001', 'bad', False, 1), ('T-001', digest, True, 1)]:
        with zipfile.ZipFile(path, 'w') as archive:
            archive.writestr('manifest.json', json.dumps(dict(task=task, sha256=sha)))
            archive.writestr('changes.patch', patch)
            archive.writestr('REPORT.md', 'report')
            archive.writestr('COMMIT_MESSAGE.txt', 'test: example')
            if extra:
                archive.writestr('../unexpected', 'bad')
        check('validate', expected)
    config = root / 'AIFlow/config.json'

    def profile(settings, task, expected, status=b'Review', **branches):
        if settings is None:
            config.unlink(missing_ok=True)
        else:
            config.write_text(settings, encoding='utf-8')
        body = patch.replace(b'+## T-001', b'+## ' + task.encode())
        body = body.replace(b'+- Status: Review', b'+Status: ' + status)
        with zipfile.ZipFile(path, 'w') as archive:
            meta = dict(task=task, sha256=hashlib.sha256(body).hexdigest(), **branches)
            archive.writestr('manifest.json', json.dumps(meta))
            archive.writestr('changes.patch', body)
            archive.writestr('REPORT.md', 'report')
            archive.writestr('COMMIT_MESSAGE.txt', 'test: profile')
        check('validate', expected)

    mm = '{"task_prefix":"MM"}'
    profile(None, 'T-001', 0, base_branch='release/V1.0')
    profile(mm, 'MM-005', 0, base_branch='main', recommended_branch='feature/mm-005-check-2')
    profile(None, 'T-001', 0, recommended_branch='docs/t-001-guide')
    for base in [None, 'HEAD', 'bad..name', '-option', 'refs/heads/main', 'a\0b', 'docs/t-001-guide']:
        profile(None, 'T-001', 1, base_branch=base, recommended_branch='docs/t-001-guide')
    for name in [False, 'docs/t-002-guide', 'docs/T-001-guide', 'docs/t-001-',
                 'fix/t-001-bad--slug', 'fix/t-001-a/b', 'fix/t-001-' + 'x' * 256]:
        profile(None, 'T-001', 1, recommended_branch=name)
    profile(None, 'MM-005', 1)
    profile(mm, 'MM-005', 0)
    profile(mm, 'MM-006', 0, b'Blocked')
    profile(mm, 'MM-006', 1, b'Done')
    profile(mm, 'T-005', 1)
    profile(mm, 'MM-05', 1)
    profile(mm, 'MM-1000', 0)
    profile('{"task_digits":4}', 'T-001', 1)
    profile('{"task_digits":4}', 'T-0001', 0)
    for invalid in ['{', '[]', '{"task_prefix":".*"}', '{"task_digits":true}',
                    '{"task_digits":0}', '{"prefix":"MM"}', ' ' * 4096 + '{}']:
        profile(invalid, 'T-001', 1)
    # Replacing a heading may leave the unchanged status as diff context.
    ledger = root / 'AIFlow/TASKS.md'
    with ledger.open('a', encoding='utf-8') as stream:
        stream.write('\n## T-001\n- Status: Review\n')
    sp.run(['git', 'add', 'AIFlow/TASKS.md'], cwd=root, check=True)
    ledger.write_bytes(ledger.read_bytes().replace(b'## T-001', b'## MM-005'))
    with (root / 'AIFlow/HANDOFF.md').open('a') as stream:
        stream.write('\nMM-005\n')
    patch = sp.check_output(['git', 'diff'], cwd=root)
    sp.run(['git', 'restore', '.'], cwd=root, check=True)
    profile(mm, 'MM-005', 0)
    print('7 baseline, 17 profile and 17 branch cases passed')
