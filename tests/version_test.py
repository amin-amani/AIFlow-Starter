"""Offline checks against an installed copy outside Git."""
import subprocess as sp
import sys
import tempfile
from pathlib import Path

source = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    sp.run([sys.executable, str(source / 'install.py'), tmp], check=True)
    flow = root / 'AIFlow'
    cli = flow / 'bin' / 'aiflow'
    marker = cli.with_name('VERSION')
    config = flow / 'config.json'

    def check(code, *expected):
        result = sp.run([sys.executable, str(cli), 'version'], cwd=root,
                        capture_output=True, text=True)
        assert result.returncode == code, result
        for line in expected:
            assert line in (result.stderr if code else result.stdout), result

    assert marker.read_bytes() == (source / 'AIFlow/bin/VERSION').read_bytes()
    check(0, 'Installed version: ' + marker.read_text().strip(), 'Project prefix: T\n', 'Minimum digits: 3')
    assert not config.exists()
    config.write_bytes(b'{"task_prefix":"MM","task_digits":4}')
    marker.write_bytes(b'v1.2.3\r\n')
    check(0, 'Installed version: v1.2.3\n', 'Project prefix: MM\n', 'Minimum digits: 4')
    marker.unlink()
    check(0, 'unknown (missing VERSION)', 'Project prefix: MM')
    assert not marker.exists()
    for bad in (b'', b'v1.2', b'v1.2.3\nextra', b'v1.0.' + b'1' * 65):
        marker.write_bytes(bad)
        check(2, 'Invalid VERSION')
    marker.write_bytes(b'v0.2.0-dev')
    config.write_bytes(b'{"task_digits":false}')
    check(2, 'Invalid task_digits')
    assert config.read_bytes() == b'{"task_digits":false}'
    print('8 installed version cases passed')
