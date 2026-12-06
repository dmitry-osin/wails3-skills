"""Persist explicit approval of exact Go dependency bytes outside the source tree."""
import hashlib
import json
from manifests import read_json

GO_LOCKS = ('go.mod', 'go.sum')


def lock_digests(project):
    return {name: hashlib.sha256((project / name).read_bytes()).hexdigest() for name in GO_LOCKS}


def is_approved(path, digests):
    try:
        return read_json(path) == {'schema': 1, 'sha256': digests}
    except (OSError, ValueError, TypeError):
        return False


def approve(path, digests):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps({'schema': 1, 'sha256': digests}, indent=2) + '\n', encoding='utf-8')
    temporary.replace(path)
