"""Opt-in external link check for Markdown and structured JSON sources."""
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request, urlopen
from urllib.error import URLError
from urllib.parse import urlsplit, urldefrag
import re
from validate_skill import ROOT, links
from manifests import read_json

URL = re.compile(r'https?://[^\s<>"\'`]+')


def text_urls(value):
    return {match.rstrip('.,;:)]}') for match in URL.findall(value)}


def json_urls(value):
    if isinstance(value, str):
        return text_urls(value)
    if isinstance(value, dict):
        value = value.values()
    elif not isinstance(value, list):
        return set()
    return set().union(*(json_urls(item) for item in value))


def collect(root):
    urls = set()
    for path in root.rglob('*.md'):
        if set(path.relative_to(root).parts) & {'.acceptance-local', '.git', 'node_modules', 'runtime-check'}:
            continue
        urls.update(text_urls(path.read_text(encoding='utf-8')))
        urls.update(url for url in links(path) if url and urlsplit(url).scheme in {'http', 'https'})
    for path in (root / 'docs').rglob('*.json'):
        urls.update(json_urls(read_json(path)))
    return sorted({urldefrag(url)[0] for url in urls if urlsplit(url).hostname})


def check(url):
    try:
        with urlopen(Request(url, headers={'User-Agent': 'wails-skill-link-check/1.2'}), timeout=12) as result:
            return (url, str(result.status), result.status < 400)
    except (URLError, OSError, ValueError) as exc:
        return (url, str(exc), False)


def main():
    urls = collect(ROOT)
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(check, urls))
    for url, status, ok in results:
        print(f'{"OK" if ok else "UNVERIFIED"} {status} {url}')
    return int(any(not ok for _, _, ok in results))


if __name__ == '__main__':
    raise SystemExit(main())
