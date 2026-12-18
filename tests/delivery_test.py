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
    print('7 cases passed')
