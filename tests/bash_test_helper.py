import os
from pathlib import Path
import shutil
import subprocess as sp


def find_bash():
    candidates = []
    if os.name == 'nt':
        git = shutil.which('git')
        if git:
            git_root = Path(git).resolve().parent.parent
            candidates.extend([
                git_root / 'usr/bin/bash.exe',
                git_root / 'mingw64/bin/bash.exe',
                git_root / 'bin/bash.exe',
            ])
        for name in ('ProgramFiles', 'ProgramW6432'):
            directory = os.environ.get(name)
            if directory:
                git_root = Path(directory) / 'Git'
                candidates.extend([
                    git_root / 'usr/bin/bash.exe',
                    git_root / 'mingw64/bin/bash.exe',
                    git_root / 'bin/bash.exe',
                ])
    else:
        bash = shutil.which('bash')
        if bash:
            candidates.append(Path(bash))

    for candidate in candidates:
        if not candidate.is_file():
            continue
        try:
            probe = sp.run(
                [str(candidate), '--noprofile', '--norc', '-c', 'exit 0'],
                capture_output=True,
            )
        except OSError:
            continue
        if probe.returncode == 0:
            return str(candidate)
    return None
