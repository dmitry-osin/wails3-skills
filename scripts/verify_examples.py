"""Local checks, explicit dependency bootstrap, and strict native verification."""
from pathlib import Path
import argparse
import os
import re
import shutil
import subprocess
import sys
ROOT = Path(__file__).resolve().parents[1]
from manifests import load_versions, version_tuple
from verify_versions import inspect_cli, stable_version, execute
from runtime_types import declaration_command, integration_command
from process_tools import run_tool

PROJECT = ROOT / 'examples' / 'desktop'
LOCKS = ('go.mod', 'go.sum', 'frontend/package-lock.json')


def frontend_command(args, env=None):
    effective = os.environ if env is None else env
    if args[0] == 'npm' and effective.get('WAILS_SKILL_NPM_CMD'):
        return [effective['WAILS_SKILL_NPM_CMD'], *args[1:]]
    if args[0] == 'tsc' and effective.get('WAILS_SKILL_TSC_JS'):
        return ['node', effective['WAILS_SKILL_TSC_JS'], *args[1:]]
    return args


def run(args, cwd=PROJECT, env=None):
    args = frontend_command(args, env)
    print('+', ' '.join(args), flush=True)
    effective = os.environ if env is None else env
    args[0] = shutil.which(args[0], path=effective.get('PATH')) or args[0]
    # Capture explicitly: hidden Windows processes may not inherit usable console handles.
    try:
        result = run_tool(args, cwd=cwd, env=env, timeout=900, capture=True, check=False)
    except subprocess.TimeoutExpired as exc:
        if exc.output:
            print(exc.output, flush=True)
        raise
    if result.stdout:
        print(result.stdout, end='' if result.stdout.endswith('\n') else '\n', flush=True)
    result.check_returncode()


def assets():
    dist = PROJECT / 'frontend' / 'dist'
    if dist.exists():
        shutil.rmtree(dist)
    shutil.copytree(PROJECT / 'frontend' / 'src', dist)


def tool_output(command):
    command = frontend_command(command)
    command[0] = shutil.which(command[0]) or command[0]
    return run_tool(command, cwd=PROJECT, capture=True, timeout=30).stdout.strip()


def check_node_version(node, expected):
    if not re.fullmatch(r'v[1-9]\d*\.\d+\.\d+', node) or int(node[1:].split('.')[0]) < int(expected['node_min']):
        raise ValueError(f'Node version mismatch: {node}; expected stable {expected["node_min"]} or newer')


def frontend_versions(expected):
    node = tool_output(['node', '--version'])
    check_node_version(node, expected)
    tsc = tool_output(['tsc', '--version'])
    if tsc != f'Version {expected["typescript_ci"]}':
        raise ValueError(f'TypeScript version mismatch: {tsc}; expected {expected["typescript_ci"]}')
    print(f'Frontend tools: {node}; {tsc}', flush=True)


def go_preflight(expected):
    go = stable_version(execute(['go', 'version'], PROJECT), 'go')
    if version_tuple(go[2:]) < version_tuple(expected['go_min']):
        raise ValueError(f'Go version below minimum: {go}')
    return go


def preflight():
    expected = load_versions(ROOT)
    if sys.version_info[:2] < version_tuple(expected['python_min']):
        raise ValueError('Python version below minimum')
    frontend_versions(expected)
    go = go_preflight(expected)
    errors = inspect_cli(PROJECT, expected)
    if errors:
        raise ValueError('; '.join(errors))
    print(f'Native tool preflight: {go}; CLI {expected["wails"]}', flush=True)


def local_checks():
    frontend_versions(load_versions(ROOT))
    env = dict(os.environ, GO111MODULE='off', GOWORK='off', GOTOOLCHAIN='local', GOFLAGS='')
    race_env = dict(env, CGO_ENABLED='1')
    if os.name == 'nt':
        race_env.update(CC='gcc', CXX='g++')
    run(['go', 'test', '-count=1', '-race', './internal/...'], env=race_env)
    run(['go', 'vet', './internal/...'], env=env)
    run(['node', '--test', *[str(p) for p in sorted((PROJECT / 'frontend/tests').glob('*.test.js'))]])
    run(['tsc', '--project', 'frontend/tsconfig.local.json'])


def go_env(readonly=True):
    env = dict(os.environ, GOWORK='off', GOTOOLCHAIN='local', GO111MODULE='on',
               GOFLAGS='-mod=readonly' if readonly else '',
               CGO_ENABLED='0' if os.name == 'nt' else '1')
    env.pop('WAILS_MCP', None)
    return env


def bootstrap():
    assets()
    run(['go', 'mod', 'tidy'], env=go_env(False))
    print('BOOTSTRAP ONLY: review and commit go.mod and go.sum; no acceptance claim')


def lock_snapshot(project=PROJECT):
    result = {}
    for name in LOCKS:
        path = project / name
        if not path.is_file() or not path.stat().st_size:
            raise ValueError(f'Missing {name}; run --bootstrap explicitly, review and commit dependency locks')
        result[name] = path.read_bytes()
    return result


def verify_dependencies(env):
    run(['go', 'mod', 'tidy', '-diff'], env=env)
    run(['go', 'mod', 'verify'], env=env)
    run([sys.executable, str(ROOT / 'scripts/verify_versions.py'), '--project', str(PROJECT), '--bundled'], env=env)


def check_configuration(tags, env):
    assets()
    flags = ['-tags', tags] if tags else []
    generate = ['wails3', 'generate', 'bindings', '-b', '-d', 'frontend/dist/bindings']
    if tags:
        generate.append(f'-f=-tags={tags}')
    run([*generate, './...'], env=env)
    run(['tsc', '--project', 'frontend/tsconfig.json'], env=env)
    run(['go', 'vet', *flags, './...'], env=env)
    run(['go', 'test', *flags, './...'], env=env)


def build_configuration(tags, env):
    (PROJECT / 'bin').mkdir(exist_ok=True)
    name = 'desktop' if tags else 'desktop-debug'
    output = 'bin/' + name + ('.exe' if os.name == 'nt' else '')
    args = ['go', 'build', '-mod=readonly', '-o', output]
    if tags:
        args.extend(['-tags', tags])
    if os.name == 'nt':
        args.append('-ldflags=-H=windowsgui')
    run([*args, '.'], env=env)


def native_checks():
    before = lock_snapshot()
    env = go_env()
    try:
        verify_dependencies(env)
        run(['npm', 'ci', '--ignore-scripts', '--no-audit', '--no-fund'], cwd=PROJECT / 'frontend')
        runtime = PROJECT / 'frontend' / 'runtime-check'
        if runtime.exists():
            shutil.rmtree(runtime)
        runtime.mkdir()
        run(['wails3', 'generate', 'runtime'], cwd=runtime, env=env)
        run(declaration_command(runtime), env=env)
        if not (runtime / 'types/index.d.ts').is_file():
            raise RuntimeError('Missing generated upstream runtime declarations')
        run(integration_command(runtime), env=env)
        run(['node', '--unhandled-rejections=strict', '--test', 'frontend/integration/runtime.mjs'], env=env)
        for tags in ('', 'production'):
            check_configuration(tags, env)
            build_configuration(tags, env)
    finally:
        if lock_snapshot() != before:
            raise RuntimeError('Dependency files changed during verification; review the diff, do not accept this build')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--native', action='store_true', help='Strict native verification; requires existing locks')
    modes.add_argument('--native-only', action='store_true', help='Strict native checks without independent local/race tests')
    modes.add_argument('--verify', action='store_true', help='Alias for strict native verification')
    modes.add_argument('--bootstrap', action='store_true', help='Resolve dependencies explicitly; not verification')
    modes.add_argument('--assets-only', action='store_true')
    modes.add_argument('--preflight', action='store_true', help='Check installed native tool versions without resolving dependencies')
    args = parser.parse_args()
    if args.assets_only:
        assets()
    elif args.preflight:
        preflight()
    elif args.bootstrap:
        go_preflight(load_versions(ROOT))
        bootstrap()
    elif args.native_only:
        lock_snapshot()
        preflight()
        native_checks()
    else:
        if args.native or args.verify:
            lock_snapshot()
            preflight()
        local_checks()
        if args.native or args.verify:
            native_checks()


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        print(f'FAIL: {exc}', file=sys.stderr)
        sys.exit(1)
