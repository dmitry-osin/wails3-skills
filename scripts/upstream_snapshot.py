"""Inventory complete tracked skill trees at immutable commits; never execute upstream code."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import re

UPSTREAMS = {
    'spf13': ('spf13/go-skills', 'wails'),
    'gophers': ('tpscloud/gophers', 'skills/wails3'),
}


def git(root, *args):
    return subprocess.check_output(['git', '--no-replace-objects', '-C', str(root), *args], timeout=30)


def origin_matches(origin, repository):
    return origin.rstrip('/').removesuffix('.git') in {
        f'https://github.com/{repository}', f'git@github.com:{repository}',
        f'ssh://git@github.com/{repository}',
    }


def inventory(root, key, revision='HEAD'):
    repository, prefix = UPSTREAMS[key]
    origin = git(root, 'remote', 'get-url', 'origin').decode().strip()
    if not origin_matches(origin, repository):
        raise ValueError(f'Unexpected origin: {origin}')
    commit = git(root, 'rev-parse', '--verify', '--end-of-options', revision + '^{commit}').decode().strip()
    if not re.fullmatch(r'[0-9a-f]{40,64}', commit):
        raise ValueError('Invalid commit ID')
    records = git(root, 'ls-tree', '-r', '-z', commit).decode().split('\0')
    entries = [item.split('\t', 1) for item in records if item]
    paths = {name: meta for meta, name in entries}
    if prefix + '/SKILL.md' not in paths or 'LICENSE' not in paths:
        raise ValueError(f'Missing required {prefix}/SKILL.md or LICENSE')
    if key == 'gophers':
        required = {prefix + '/references/building.md', prefix + '/references/frontend.md'}
        if not required <= paths.keys():
            raise ValueError(f'Missing known upstream references: {required - paths.keys()}')
    files = []
    for name, meta in sorted(paths.items()):
        if not (name == 'LICENSE' or name.startswith(prefix + '/') or
                key == 'gophers' and name.startswith(('skills/wails2/', 'examples/wails3/'))):
            continue
        if not meta.startswith(('100644 blob ', '100755 blob ')):
            raise ValueError(f'Unsupported tracked file type: {name}')
        content = git(root, 'show', f'{commit}:{name}')
        if name.endswith('/SKILL.md') and not content.strip():
            raise ValueError(f'Empty skill: {name}')
        files.append({'path': name, 'sha256': hashlib.sha256(content).hexdigest()})
    return {'origin': origin, 'commit': commit, 'files': files,
            'evidence': 'local tracked inventory only; authenticity and semantic parity require review'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in UPSTREAMS:
        p.add_argument('--' + key, type=Path, required=True)
        p.add_argument('--' + key + '-revision', default='HEAD')
    args = p.parse_args()
    print(json.dumps({key: inventory(getattr(args, key), key, getattr(args, key + '_revision')) for key in UPSTREAMS}, indent=2))


if __name__ == '__main__':
    main()
