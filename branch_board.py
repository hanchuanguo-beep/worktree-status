"""Worktree Status · 工作树状态"""

import argparse
from pathlib import Path
import subprocess
import sys


def git(directory, *args):
    return subprocess.run(
        ['git', '-C', str(directory), *args],
        capture_output=True, check=True,
    ).stdout


def worktrees(directory):
    entry = {}
    for field in git(directory, 'worktree', 'list', '--porcelain', '-z').split(b'\0'):
        if not field:
            if entry:
                yield entry
                entry = {}
            continue
        key, _, value = field.partition(b' ')
        entry[key] = value.decode(sys.getfilesystemencoding(), 'surrogateescape')
    if entry:
        yield entry


def status(entry):
    for flag in (b'bare', b'prunable'):
        if flag in entry:
            return flag.decode()
    try:
        changes = git(entry[b'worktree'], 'status', '--porcelain=v1', '-z')
    except subprocess.CalledProcessError:
        return 'unavailable'
    return 'changed' if changes else 'clean'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', nargs='?', type=Path, default=Path.cwd())
    args = parser.parse_args()
    try:
        entries = list(worktrees(args.directory))
        print(f'工作树状态 · {len(entries)} 个工作树')
        labels = {'clean': '干净', 'changed': '有改动', 'bare': '裸仓库',
                  'prunable': '可清理', 'unavailable': '无法读取'}
        for entry in entries:
            branch = entry.get(b'branch', '').removeprefix('refs/heads/')
            revision = branch or entry.get(b'HEAD', '')[:8] or '-'
            print(f'  {revision}  [{labels[status(entry)]}]')
            print(f'    {entry[b"worktree"]!r}')
    except (OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'Git worktree scan failed: {error}\n')


if __name__ == '__main__':
    main()
