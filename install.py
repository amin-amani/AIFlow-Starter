#!/usr/bin/env python3
"""Install into an existing directory, never overwrite existing entries."""
import argparse
import shutil
import sys
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('destination', type=Path)
root = parser.parse_args().destination.resolve()
# Frozen installers read the Starter payload bundled at build time.
frozen = getattr(sys, 'frozen', False)
src = Path(sys._MEIPASS if frozen else Path(__file__).parent).resolve()
if not root.is_dir() or src == root or src in root.parents:
    parser.error('Choose an existing directory outside the starter.')
flow = root / 'AIFlow'
if flow.exists() or flow.is_symlink():
    parser.error('AIFlow already exists. Compare manually; no files copied.')
shutil.copytree(src / 'AIFlow', flow, symlinks=True)
for name in ('tasks', 'handoff'):
    target = flow / (name.upper() + '.md')
    target.unlink()
    shutil.copyfile(flow / 'templates' / ('initial-' + name + '.md'), target)
for name in ('AGENTS.md', 'commit_template.txt'):
    try:
        with (root / name).open('xb') as dest:
            dest.write((src / name).read_bytes())
    except FileExistsError:
        print('Skipped existing', name, '— review and merge manually; check migration-preview before export.')
print('Installed:', flow, '— configure PROJECT.md and review before staging.')
