"""Build and validate the full and installable Agent Skill ZIPs (Python 3.10+)."""
import argparse
import hashlib
from pathlib import Path, PurePosixPath
import shutil
import stat
import sys
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from manifests import load_versions
from package_contract import delivery_files
from validate_skill import validate

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'wails3-stable'
PROFILES = ('full', 'skill')
CHECKSUMS = 'SHA256SUMS.txt'


def safe_source(root, name):
    relative = PurePosixPath(name)
    if not relative.parts or relative.is_absolute() or '..' in relative.parts or '\\' in name or ':' in name or relative.as_posix() != name:
        raise ValueError(f'Unsafe delivery path: {name}')
    path = root
    for part in relative.parts:
        path = path / part
        if path.is_symlink():
            raise ValueError(f'Symlink in delivery path: {name}')
    if not path.is_file() or not path.stat().st_size:
        raise ValueError(f'Missing or empty delivery file: {name}')
    return path


def stage_profile(root, staged, profile):
    names = sorted(delivery_files(profile))
    if len(names) != len(set(names)):
        raise ValueError(f'Duplicate delivery paths in {profile} profile')
    for name in names:
        source = safe_source(root, name)
        target = staged / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    errors = validate(staged, installed=True, profile=profile)
    if errors:
        raise ValueError(f'{profile} profile validation failed:\n' + '\n'.join(errors))
    return names


def archive_profile(staged, names, destination):
    # Fixed timestamps, ordering and modes make packaging repeatable for identical bytes.
    with ZipFile(destination, 'w', compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for name in names:
            info = ZipInfo(f'{PREFIX}/{name}', (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            archive.writestr(info, (staged / name).read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(destination) as archive:
        expected = [f'{PREFIX}/{name}' for name in names]
        if archive.namelist() != expected or archive.testzip() is not None:
            raise ValueError(f'Archive verification failed: {destination.name}')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_tag(root, tag):
    version = load_versions(root)['skill']
    if tag is not None and tag != f'v{version}':
        raise ValueError(f'Release tag must match versions.json: expected v{version}, got {tag}')
    return version


def build_release(root, output, tag=None):
    version = check_tag(root, tag)
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.release-', dir=output) as directory:
        temporary = Path(directory)
        artifacts = []
        for profile in PROFILES:
            staged = temporary / profile / PREFIX
            source = root if profile == "full" else temporary / "full" / PREFIX
            names = stage_profile(source, staged, profile)
            check_tag(staged, f"v{version}")
            destination = temporary / f'{PREFIX}-{profile}.zip'
            archive_profile(staged, names, destination)
            artifacts.append(destination)
            print(f'PASS: {profile} profile, {len(names)} files', flush=True)
        checksums = temporary / CHECKSUMS
        checksums.write_bytes(''.join(f'{digest(path)}  {path.name}\n' for path in artifacts).encode('ascii'))
        # Publish only after both profiles and their archives have been verified.
        for path in (*artifacts, checksums):
            path.replace(output / path.name)
    print(f'PASS: v{version} release artifacts in {output}', flush=True)
    return tuple(output / path.name for path in (*artifacts, checksums))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=ROOT / 'release-dist')
    parser.add_argument('--tag', help='Require an exact v<skill-version> release tag')
    args = parser.parse_args()
    try:
        build_release(ROOT, args.output_dir.resolve(), args.tag)
    except (OSError, ValueError) as exc:
        print(f'FAIL: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
