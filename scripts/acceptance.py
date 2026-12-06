"""Independent Windows acceptance stages; only the standard library is needed to start."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone

from manifests import load_versions, version_tuple
from package_contract import module_errors
from lock_approval import lock_digests, is_approved, approve
from process_tools import run_tool

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / 'examples/desktop'
FRONTEND = PROJECT / 'frontend'
WORK = ROOT / '.acceptance-local'
LOCKS = ('go.mod', 'go.sum', 'frontend/package-lock.json')
MODULE = 'github.com/wailsapp/wails/v3'


class Blocked(RuntimeError):
    """A prerequisite is unavailable rather than a test assertion failing."""


def clean_env(source):
    env = dict(source, GOWORK='off', GOTOOLCHAIN='local', GO111MODULE='on',
               GOFLAGS='-mod=readonly', CGO_ENABLED='0', PYTHONUTF8='1')
    env.update(GOOS='windows', GOARCH='amd64')
    env.pop('WAILS_MCP', None)
    env.pop('WAILS_SKILL_TSC_JS', None)
    env.pop('WAILS_SKILL_NPM_CMD', None)
    return env


def clean_output(message):
    # Strip OSC (including hyperlinks), CSI and other simple terminal escapes.
    message = re.sub(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)", "", message)
    message = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", message)
    return re.sub(r"\x1b[@-_]", "", message).replace("\r\n", "\n").replace("\r", "\n")


def prepend_path(env, path):
    env['PATH'] = str(path) + os.pathsep + env.get('PATH', '')


def check_version(output, prefix, minimum):
    match = re.fullmatch(re.escape(prefix) + r'([1-9]\d*\.\d+\.\d+)', output.strip())
    if not match or version_tuple(match[1]) < minimum:
        raise Blocked(f'Unsupported version: {output}; minimum {minimum}')
    return match[1]


def cli_matches(output, baseline):
    rows = [line.strip().split() for line in output.splitlines()]
    paths = [row[1:] for row in rows if row and row[0] == 'path']
    modules = [row[1:3] for row in rows if row and row[0] == 'mod']
    return (paths == [[MODULE + '/cmd/wails3']] and modules == [[MODULE, baseline]]
            and not any(row and row[0] == '=>' for row in rows))


def final_code(statuses, provisional=False):
    if not statuses or any(value != 'PASS' for value in statuses.values()):
        return 1
    return 2 if provisional else 0


class Acceptance:
    def __init__(self, report, options):
        self.report = report
        self.options = options
        self.env = clean_env(os.environ)
        self.status = {}
        self.provisional = False
        self.locks = None
        self.npm_lock = None
        self.versions = load_versions(ROOT)
        self.python = WORK / 'venv/Scripts/python.exe'
        self.audit_python = WORK / 'audit-venv/Scripts/python.exe'
        self.tsc = WORK / 'frontend-tools/node_modules/typescript/bin/tsc'
        self.tools = WORK / 'tools'
        self.approval = WORK / 'go-lock-approval.json'
        self.python_counts = None
        self.ts_lock = None

    def log(self, message):
        message = clean_output(message)
        print(message, flush=True)
        with self.report.open('a', encoding='utf-8') as stream:
            print(message, file=stream)

    def locate(self, name):
        return shutil.which(name, path=self.env.get('PATH'))

    def require(self, name):
        path = self.locate(name)
        if not path:
            raise Blocked(f'{name} not found on PATH')
        return path

    def command(self, args, cwd=ROOT, env=None, capture=False, timeout=900):
        args = [str(arg) for arg in args]
        effective = self.env if env is None else env
        # Resolve against the child PATH, not the parent process PATH on Windows.
        executable = shutil.which(args[0], path=effective.get('PATH'))
        if executable:
            args[0] = executable
        self.log('+ ' + subprocess.list2cmdline(args))
        try:
            result = run_tool(args, cwd=cwd, env=effective, capture=True,
                              timeout=timeout, check=False)
        except subprocess.TimeoutExpired as exc:
            output = exc.output or b''
            self.log(output.decode('utf-8', errors='replace') if isinstance(output, bytes) else output)
            raise
        if result.stdout:
            self.log(result.stdout.rstrip())
        self.log(f'EXIT: {result.returncode}')
        if result.returncode:
            raise subprocess.CalledProcessError(result.returncode, args, output=clean_output(result.stdout))
        return clean_output(result.stdout).strip() if capture else None

    def stage(self, name, action, needs=()):
        self.log(f'\n=== {name} ===')
        missing = [key for key in needs if self.status.get(key) != 'PASS']
        if missing:
            self.status[name] = 'BLOCKED'
            self.log('BLOCKED: prerequisites: ' + ', '.join(missing))
            return
        try:
            action()
        except (Blocked, OSError, subprocess.TimeoutExpired) as exc:
            self.status[name] = 'BLOCKED'
            self.log(f'BLOCKED: {exc}')
        except (ValueError, RuntimeError, subprocess.SubprocessError) as exc:
            self.status[name] = 'FAIL'
            self.log(f'FAIL: {exc}')
        else:
            self.status[name] = 'PASS'
            self.log(f'PASS: {name}')

    def inventory(self):
        if self.options.gcc_bin:
            prepend_path(self.env, Path(self.options.gcc_bin).resolve())
        # Prefer an already configured compiler, then known MSYS2 roots.
        if not self.locate('gcc'):
            roots = [self.env.get('MSYS2_ROOT'), self.env.get('MSYS2_HOME'), r'C:\msys64']
            for root in filter(None, roots):
                candidate = Path(root) / 'ucrt64/bin'
                if (candidate / 'gcc.exe').is_file():
                    prepend_path(self.env, candidate)
                    break
        for name in ('python', 'go', 'wails3', 'node', 'npm', 'tsc', 'gcc', 'git'):
            self.log(f'{name} located: {self.locate(name) or "NOT FOUND"}')
        self.log(f'Python selected: {sys.executable} ({platform.python_version()})')
        self.log(f'Caller CGO_ENABLED: {os.environ.get("CGO_ENABLED", "unset")}; native Windows checks use CGO_ENABLED=0')

    def python_version(self):
        if sys.version_info[:2] < version_tuple(self.versions['python_min']):
            raise Blocked('Python below minimum')

    def python_deps(self):
        self.command([sys.executable, '-m', 'venv', self.python.parents[1]])
        self.command([self.python, '-m', 'pip', 'install', '-r', 'requirements-dev.txt'],
                     env=dict(self.env, PYYAML_FORCE_LIBYAML='0'))
        self.command([self.python, '-c', 'import yaml, markdown_it; print(yaml.__version__, markdown_it.__version__)'])

    def go_version(self):
        self.require('go')
        output = self.command(['go', 'version'], capture=True, timeout=30)
        parts = output.split()
        if len(parts) != 4 or parts[:2] != ['go', 'version'] or parts[3] != 'windows/amd64':
            raise Blocked(f'Expected native Windows amd64 Go: {output}')
        check_version(parts[2], 'go', version_tuple(self.versions['go_min']))
        self.command(['go', 'env', '-json', 'GOOS', 'GOARCH', 'CGO_ENABLED', 'CC', 'CXX'], timeout=30)

    def node_version(self):
        self.require('node')
        output = self.command(['node', '--version'], capture=True, timeout=30)
        check_version(output, 'v', (int(self.versions['node_min']), 0, 0))

    def record_python_counts(self, output):
        summaries = [line.removeprefix('PYTHON_COUNTS: ') for line in output.splitlines()
                     if line.startswith('PYTHON_COUNTS: ')]
        if len(summaries) != 1:
            raise ValueError('Missing Python test count summary')
        self.python_counts = json.loads(summaries[0])

    def python_regressions(self):
        try:
            output = self.command([self.python, 'scripts/run_regressions.py'], capture=True)
        except subprocess.CalledProcessError as exc:
            if exc.output and 'PYTHON_COUNTS: ' in exc.output:
                self.record_python_counts(exc.output)
            raise
        self.record_python_counts(output)
        if self.python_counts['ran'] <= 0 or self.python_counts['passed'] <= 0:
            raise ValueError('No Python tests passed')

    def npm(self, args, cwd=ROOT):
        executable = self.env.get('WAILS_SKILL_NPM_CMD') or self.require('npm.cmd')
        self.command([executable, *args], cwd=cwd)

    def npm_version(self):
        executable = self.require('npm.cmd')
        self.env['WAILS_SKILL_NPM_CMD'] = executable
        self.npm(['--version'])

    def typescript(self):
        folder = self.tsc.parents[3]
        folder.mkdir(parents=True, exist_ok=True)
        for name in ('package.json', 'package-lock.json'):
            shutil.copyfile(ROOT / 'scripts/frontend-tools' / name, folder / name)
        self.ts_lock = (folder / 'package-lock.json').read_bytes()
        self.npm(['ci', '--ignore-scripts', '--no-audit', '--no-fund'], cwd=folder)
        if (folder / 'package-lock.json').read_bytes() != self.ts_lock:
            raise ValueError('TypeScript lockfile changed during installation')
        output = self.command(['node', self.tsc, '--version'], capture=True)
        if output != f'Version {self.versions["typescript_ci"]}':
            raise ValueError(f'Unexpected local TypeScript: {output}')
        self.env['WAILS_SKILL_TSC_JS'] = str(self.tsc)
        prepend_path(self.env, self.tsc.parents[2] / '.bin')

    def wails(self):
        current = self.locate('wails3')
        if current:
            try:
                info = self.command(['go', 'version', '-m', current], capture=True)
                if cli_matches(info, self.versions['wails']):
                    return
            except subprocess.SubprocessError:
                self.log('Existing Wails CLI could not be verified; trying isolated installation')
        folder = self.tools / 'wails'
        folder.mkdir(parents=True, exist_ok=True)
        env = dict(self.env, GOBIN=str(folder), GOFLAGS='')
        self.command(['go', 'install', f'{MODULE}/cmd/wails3@{self.versions["wails"]}'], env=env)
        executable = folder / 'wails3.exe'
        if not cli_matches(self.command(['go', 'version', '-m', executable], capture=True), self.versions['wails']):
            raise ValueError('Isolated Wails CLI build information does not match baseline')
        prepend_path(self.env, folder)

    def gcc(self):
        if self.options.gcc_bin and not (Path(self.options.gcc_bin).resolve() / 'gcc.exe').is_file():
            raise Blocked('Explicit GCC bin directory does not contain gcc.exe')
        executable = self.require('gcc')
        self.command([executable, '--version'])
        target = self.command([executable, '-dumpmachine'], capture=True)
        library = self.command([executable, '--print-file-name=libsynchronization.a'], capture=True)
        if target != 'x86_64-w64-mingw32' or not Path(library).is_file():
            raise Blocked(f'GCC target or MinGW-w64 race library incompatible: {target}; {library}')

    def pure_go(self, args, race=False):
        env = dict(self.env, GO111MODULE='off', GOFLAGS='')
        if race:
            env.update(CGO_ENABLED='1', CC='gcc', CXX='g++')
        self.command(['go', *args, './internal/...'], cwd=PROJECT, env=env)

    def example(self, *args):
        self.command([sys.executable, 'scripts/verify_examples.py', *args])

    def go_locks(self):
        errors = module_errors(PROJECT / 'go.mod', self.versions)
        if errors:
            raise ValueError('; '.join(errors))
        path = PROJECT / 'go.sum'
        explicit = getattr(self.options, 'approve_go_locks', False)
        if not path.is_file() or not path.stat().st_size:
            if self.options.no_bootstrap or explicit:
                raise Blocked('go.sum missing or empty; approval requires existing reviewed locks')
            self.provisional = True
            self.log('PROVISIONAL: resolving Go dependencies; approval requires a subsequent explicit run')
            self.example('--bootstrap')
        self.locks = {name: (PROJECT / name).read_bytes() for name in LOCKS}
        if not all(self.locks.values()):
            raise ValueError('Empty dependency lock')
        errors = module_errors(PROJECT / 'go.mod', self.versions)
        if errors:
            raise ValueError('; '.join(errors))
        digests = lock_digests(PROJECT)
        if explicit:
            approve(self.approval, digests)
            self.log('Go dependency approval recorded for the exact lock hashes')
        self.provisional = not is_approved(self.approval, digests)
        if self.provisional:
            self.log('PROVISIONAL: Go dependency hashes have not been explicitly approved')

    def native_build(self):
        # Never mistake an older binary for a successful new build.
        for name in ('desktop-debug.exe', 'desktop.exe'):
            (PROJECT / 'bin' / name).unlink(missing_ok=True)
        self.example('--native-only')
        for name in ('desktop-debug.exe', 'desktop.exe'):
            if not (PROJECT / 'bin' / name).is_file():
                raise ValueError(f'Native build did not produce {name}')

    def freeze(self):
        for name, value in (self.locks or {}).items():
            if (PROJECT / name).read_bytes() != value:
                raise ValueError(f'Dependency changed: {name}')
        if self.npm_lock is None:
            raise Blocked('No initial frontend lock snapshot')
        if (FRONTEND / 'package-lock.json').read_bytes() != self.npm_lock:
            raise ValueError('Frontend lock changed')
        if self.ts_lock is not None and (self.tsc.parents[3] / 'package-lock.json').read_bytes() != self.ts_lock:
            raise ValueError('TypeScript tool lock changed')
        if self.locks is None:
            raise Blocked('Go lock snapshot unavailable; frontend lock unchanged')

    def scanner(self):
        self.tools.mkdir(parents=True, exist_ok=True)
        self.command(['go', 'install', 'golang.org/x/vuln/cmd/govulncheck@v1.10.0'],
                     env=dict(self.env, GOBIN=str(self.tools), GOFLAGS=''))

    def go_scan(self, tags=()):
        self.command([self.tools / 'govulncheck.exe', *tags, './...'], cwd=PROJECT)

    def python_scanner(self):
        self.command([sys.executable, '-m', 'venv', self.audit_python.parents[1]])
        self.command([self.audit_python, '-m', 'pip', 'install', 'pip-audit==2.10.1'])

    def hashes(self):
        for name in (*LOCKS, 'bin/desktop-debug.exe', 'bin/desktop.exe'):
            path = PROJECT / name
            digest = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else 'MISSING'
            self.log(f'{name} SHA256 {digest}')

    def run(self):
        self.inventory()
        self.npm_lock = (FRONTEND / 'package-lock.json').read_bytes() if (FRONTEND / 'package-lock.json').is_file() else None
        self.log('Hashes before checks (existing artifacts may be stale):')
        self.hashes()
        self.stage('Python version', self.python_version)
        self.stage('Go version', self.go_version)
        self.stage('Node version', self.node_version)
        self.stage('npm', self.npm_version, ('Node version',))
        self.stage('GCC race prerequisites', self.gcc)
        self.stage('Git', lambda: self.command([self.require('git'), '--version']))
        self.stage('Python dependencies', self.python_deps, ('Python version',))
        self.stage('Skill structure', lambda: self.command([self.python, 'scripts/validate_skill.py']), ('Python dependencies',))
        self.stage('Python regressions', self.python_regressions, ('Python dependencies',))
        self.stage('Local TypeScript', self.typescript, ('npm',))
        self.stage('Node tests', lambda: self.command(['node', '--test', *sorted((FRONTEND / 'tests').glob('*.test.js'))], cwd=PROJECT), ('Node version',))
        self.stage('Local TypeScript check', lambda: self.command(['node', self.tsc, '--project', 'frontend/tsconfig.local.json'], cwd=PROJECT), ('Local TypeScript',))
        self.stage('Independent Go tests', lambda: self.pure_go(['test', '-count=1']), ('Go version',))
        self.stage('Independent Go vet', lambda: self.pure_go(['vet']), ('Go version',))
        self.stage('Go race detector', lambda: self.pure_go(['test', '-count=1', '-race'], race=True), ('Go version', 'GCC race prerequisites'))
        self.stage('Wails CLI', self.wails, ('Go version',))
        self.stage('Wails doctor', lambda: self.command(['wails3', 'doctor'], env=dict(self.env, NO_COLOR='1', TERM='dumb')), ('Wails CLI',))
        self.stage('Go dependency locks', self.go_locks, ('Go version', 'Python version'))
        self.stage('Native debug/production build', self.native_build, ('Go dependency locks', 'Wails CLI', 'Wails doctor', 'Local TypeScript', 'npm'))
        self.stage('Go scanner installation', self.scanner, ('Go version',))
        self.stage('Go debug vulnerability scan', self.go_scan, ('Go scanner installation', 'Go dependency locks'))
        self.stage('Go production vulnerability scan', lambda: self.go_scan(('-tags', 'production')), ('Go scanner installation', 'Go dependency locks'))
        self.stage('Python scanner installation', self.python_scanner, ('Python version',))
        self.stage('Python dependency scan', lambda: self.command([self.audit_python, '-m', 'pip_audit', '--strict', '-r', 'requirements-dev.txt']), ('Python scanner installation',))
        self.stage('npm lock vulnerability scan', lambda: self.npm(['audit', '--audit-level=low'], cwd=FRONTEND), ('npm',))
        self.stage('TypeScript tool vulnerability scan', lambda: self.npm(['audit', '--audit-level=low'], cwd=self.tsc.parents[3]), ('Local TypeScript',))
        self.stage('Dependency freeze', self.freeze)
        self.log('Hashes after checks (only a PASS native build establishes new artifacts):')
        self.hashes()
        return final_code(self.status, self.provisional)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--no-bootstrap', action='store_true')
    parser.add_argument('--gcc-bin')
    parser.add_argument('--approve-go-locks', action='store_true', help='Explicitly approve existing reviewed go.mod and go.sum bytes')
    args = parser.parse_args()
    report = ROOT / 'acceptance-report.txt'
    report.write_text(f'Wails skill Windows acceptance | {datetime.now(timezone.utc).isoformat()}\n', encoding='utf-8')
    runner = None
    code = 1
    try:
        if os.name != 'nt':
            raise Blocked('Windows is required; this runner does not claim Linux/macOS acceptance')
        WORK.mkdir(parents=True, exist_ok=True)
        runner = Acceptance(report, args)
        runner.log(f'Skill {runner.versions["skill"]}; Wails {runner.versions["wails"]}; OS {platform.platform()}')
        code = runner.run()
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        with report.open('a', encoding='utf-8') as stream:
            print(f'BLOCKED: {exc}', file=stream)
        print(f'BLOCKED: {exc}')
    finally:
        with report.open('a', encoding='utf-8') as stream:
            if runner:
                print('\n=== SUMMARY ===', file=stream)
                for name, status in runner.status.items():
                    print(f'{status}: {name}', file=stream)
            if runner and runner.provisional:
                print('PROVISIONAL: review Go locks; rerun with -NoBootstrap -ApproveGoLocks.', file=stream)
            if runner and runner.python_counts is not None:
                print('Python regression counts: ' + json.dumps(runner.python_counts, sort_keys=True), file=stream)
            print('SKIPPED: manual native smoke, upstream comparison, Linux/macOS, real agent evaluation.', file=stream)
            print(f'FINAL EXIT: {code}', file=stream)
        print(f'Report: {report}; exit {code}')
    return code


if __name__ == '__main__':
    sys.exit(main())
