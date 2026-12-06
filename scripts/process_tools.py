"""Run selected tools without a new console; bound timeout cleanup to the child tree."""
import os
from pathlib import PureWindowsPath
import signal
import subprocess
import tempfile


def batch_command(args, env, windows=None):
    windows = os.name == 'nt' if windows is None else windows
    if not windows or PureWindowsPath(args[0]).suffix.lower() not in {'.cmd', '.bat'}:
        return args, {}
    # Only controlled arguments are passed to batch wrappers. Reject shell expansion.
    if any(any(char in arg for char in '%!"\r\n') for arg in args):
        raise ValueError('Unsafe characters in Windows batch arguments')
    shell = env.get('COMSPEC') or str(PureWindowsPath(env.get('SystemRoot', r'C:\Windows')) / 'System32/cmd.exe')
    command = ' '.join('"' + arg + '"' for arg in args)
    return f'"{shell}" /d /s /v:off /c "{command}"', {'executable': shell}


def stop_tree(process):
    if os.name == 'nt':
        if process.poll() is not None:
            return
        # Never kill by executable name; target only the process started by this run.
        try:
            subprocess.run(['taskkill.exe', '/PID', str(process.pid), '/T', '/F'],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                           timeout=15, check=False, creationflags=subprocess.CREATE_NO_WINDOW)
        except (OSError, subprocess.SubprocessError):
            pass
        if process.poll() is None:
            process.kill()
    else:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    process.wait(timeout=15)


def run_tool(args, *, cwd, env=None, timeout=900, capture=False, check=True):
    effective = dict(os.environ if env is None else env)
    args = [str(arg) for arg in args]
    command, extra = batch_command(args, effective)
    options = dict(cwd=cwd, env=effective, **extra)
    if os.name == 'nt':
        options['creationflags'] = subprocess.CREATE_NO_WINDOW
    else:
        options['start_new_session'] = True
    # A file, rather than a pipe, prevents inherited handles from blocking reads after timeout.
    with tempfile.TemporaryFile() as output:
        if capture:
            options.update(stdout=output, stderr=subprocess.STDOUT)
        with subprocess.Popen(command, **options) as process:
            try:
                code = process.wait(timeout=timeout)
            except (subprocess.TimeoutExpired, KeyboardInterrupt) as exc:
                stop_tree(process)
                if isinstance(exc, subprocess.TimeoutExpired) and capture:
                    output.seek(0)
                    exc.output = output.read().decode('utf-8', errors='replace')
                raise
        output.seek(0)
        result = subprocess.CompletedProcess(args, code, output.read().decode('utf-8', errors='replace') if capture else None)
    if check:
        result.check_returncode()
    return result
