"""Bounded, local-only delivery diagnostics. Never serialize exception text."""
import datetime as dt
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import time


class DiagnosticError(Exception):
    pass


class Run:
    def __init__(self, root, command, version):
        self.command = command
        self.version = version
        self.stage = 'parsing'
        self.last = None
        home = Path.home()
        parent = Path(os.environ.get('LOCALAPPDATA' if os.name == 'nt' else 'XDG_STATE_HOME')
                      or (home / ('AppData/Local' if os.name == 'nt' else '.local/state')))
        if not parent.is_absolute():
            raise DiagnosticError('Use an absolute user state directory')
        # Normalize parent aliases (e.g. macOS /var or Windows short paths).
        # Do not follow a link or junction at the private directory itself.
        directory = parent.resolve() / 'aiflow-diagnostics'
        root = root.resolve()
        if directory == root or root in directory.parents:
            raise DiagnosticError('Use a state directory outside the project')
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        info = directory.lstat()
        reparse = getattr(info, 'st_file_attributes', 0) & getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 0)
        if not stat.S_ISDIR(info.st_mode) or reparse or (os.name != 'nt' and
                (info.st_uid != os.getuid() or info.st_mode & 0o077)):
            raise DiagnosticError('Use a private, user-owned state directory (0700 on POSIX)')
        fd, name = tempfile.mkstemp(prefix='run-', suffix='.jsonl', dir=directory)
        self.path = Path(name)
        self.stream = os.fdopen(fd, 'w', encoding='utf-8')
        print('Diagnostics:', self.path, file=sys.stderr)
        try:
            self.write('started')
            cutoff = time.time() - 30 * 86400
            for old in directory.glob('run-*.jsonl'):
                info = old.lstat()
                if stat.S_ISREG(info.st_mode) and info.st_mtime < cutoff:
                    old.unlink(missing_ok=True)
        except (OSError, DiagnosticError):
            self.stream.close()
            raise

    def write(self, outcome, **fields):
        item = dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(), run_id=self.path.stem,
                    version=self.version, command=self.command, stage=self.stage,
                    outcome=outcome, last_success=self.last, **fields)
        try:
            self.stream.write(json.dumps(item) + '\n')
            self.stream.flush()
            os.fsync(self.stream.fileno())
        except OSError:
            raise DiagnosticError('Cannot persist delivery diagnostics') from None

    def step(self, stage):
        self.write('ok')
        self.last = self.stage
        self.stage = stage
        self.write('started')

    def finish(self, status, cause):
        try:
            if not status:
                self.last = self.stage
            partial = self.stage in ('switch', 'apply', 'commit', 'push') and bool(status)
            self.write('failed' if status else 'ok', exit_status=status, cause=cause,
                       partial_state_possible=partial,
                       next_step=('Inspect git status and verify local/remote refs; do not retry blindly' if partial
                                  else 'Review the reported stage and use preflight before retrying' if status
                                  else 'Review and test; no merge is automatic'))
        finally:
            try:
                self.stream.close()
            finally:
                print('Diagnostics:', self.path, file=sys.stderr)
