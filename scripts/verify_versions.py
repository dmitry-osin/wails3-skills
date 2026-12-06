"""Read-only project version inspection; missing evidence fails the check."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import shutil
from manifests import load_versions
from process_tools import run_tool
ROOT = Path(__file__).resolve().parents[1]

MODULE = 'github.com/wailsapp/wails/v3'


def execute(args, cwd):
    env = dict(os.environ, GOTOOLCHAIN='local', GOPROXY='off', GOSUMDB='off', GOFLAGS='-mod=readonly')
    args = [shutil.which(args[0], path=env.get("PATH")) or args[0], *args[1:]]
    return run_tool(args, cwd=cwd, env=env, capture=True, timeout=60).stdout.strip()


def stable_version(text, prefix='v'):
    pattern = rf'(?<![\w.])({re.escape(prefix)}\d+\.\d+\.\d+)(?![\w.+-])'
    found = re.findall(pattern, text)
    if len(set(found)) != 1:
        raise ValueError(f'Cannot establish stable version: {text}')
    return found[0]


def inspect_go(project, expected):
    errors = []
    module = json.loads(execute(['go', 'list', '-m', '-mod=readonly', '-json', MODULE], project))
    if module.get('Replace'):
        errors.append('Effective module has a replacement; inspect source manually')
    if module.get('Version') != expected['wails']:
        errors.append(f"Go module mismatch: {module.get('Version')}")
    go = stable_version(execute(['go', 'version'], project), 'go')
    if tuple(map(int, go[2:].split('.'))) < tuple(map(int, expected['go_min'].split('.'))):
        errors.append(f'Go version too old: {go}')
    return errors


def inspect_cli(project, expected):
    executable = shutil.which('wails3')
    if not executable:
        return ['Wails CLI not on PATH']
    output = execute(['go', 'version', '-m', executable], project)
    rows = [line.strip().split() for line in output.splitlines()]
    paths = [row[1:] for row in rows if row and row[0] == 'path']
    modules = [row[1:] for row in rows if row and row[0] == 'mod']
    if paths != [[MODULE + '/cmd/wails3']]:
        return ['Unexpected CLI build path']
    if len(modules) != 1 or modules[0][:2] != [MODULE, expected['wails']]:
        return ['CLI build module/version mismatch']
    if any(row and row[0] == '=>' for row in rows):
        return ['CLI contains module replacements']
    return []


def inspect_npm(frontend, expected):
    package = json.loads((frontend / 'package.json').read_text(encoding='utf-8'))
    declared = {**package.get('dependencies', {}), **package.get('devDependencies', {})}.get('@wailsio/runtime')
    lock = json.loads((frontend / 'package-lock.json').read_text(encoding='utf-8'))
    locked = lock.get('packages', {}).get('node_modules/@wailsio/runtime', {}).get('version')
    installed = json.loads((frontend / 'node_modules/@wailsio/runtime/package.json').read_text(encoding='utf-8')).get('version')
    return [] if declared == locked == installed == expected['runtime'] else [f'Runtime mismatch: declared={declared}, locked={locked}, installed={installed}']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--frontend', default='frontend')
    parser.add_argument('--bundled', action='store_true', help='Explicitly select bundled runtime; inspect handler and imports separately')
    args = parser.parse_args()
    try:
        expected = load_versions(ROOT)
    except (OSError, ValueError, TypeError) as exc:
        print(f'Invalid manifest: {exc}', file=sys.stderr)
        return 1
    checks = [(inspect_go, args.project), (inspect_cli, args.project)]
    if not args.bundled:
        checks.append((inspect_npm, args.project / args.frontend))
    errors = []
    for check, path in checks:
        try:
            errors.extend(check(path, expected))
        except subprocess.CalledProcessError as exc:
            errors.append(f'{check.__name__}: {exc.output.strip() if exc.output else exc}')
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            errors.append(f'{check.__name__}: {exc}')
    if args.bundled:
        print('Bundled runtime selected; runtime handler/import review still required')
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        return 1
    print('PASS: selected tool versions match baseline; native compatibility not tested')
    return 0


if __name__ == '__main__':
    sys.exit(main())
