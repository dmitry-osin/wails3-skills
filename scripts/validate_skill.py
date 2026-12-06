"""Validate skill frontmatter and CommonMark links (Python 3.10+)."""
from pathlib import Path
import re
import argparse
import sys
from urllib.parse import unquote, urlsplit
import yaml
from manifests import load_versions, load_registry
from package_contract import check_delivery, check_license, check_body
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
MD = MarkdownIt('commonmark')
ALLOWED = {'name', 'description', 'license', 'compatibility', 'metadata', 'allowed-tools'}


class UniqueLoader(yaml.SafeLoader):
    """Reject duplicate keys in mappings at every depth."""


def unique_mapping(loader, node):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node)
        if not isinstance(key, str) or key in result:
            raise yaml.YAMLError(f'Non-string or duplicate key: {key!r}')
        result[key] = loader.construct_object(value_node)
    return result


UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping)


def frontmatter(content):
    lines = content.splitlines()
    if not lines or lines[0] != '---' or '---' not in lines[1:]:
        return {}
    end = lines.index('---', 1)
    fields = yaml.load('\n'.join(lines[1:end]), Loader=UniqueLoader)
    if not isinstance(fields, dict):
        raise ValueError('Frontmatter must be a mapping')
    return fields


def valid_string(value, maximum):
    return isinstance(value, str) and 1 <= len(value.strip()) <= maximum


def metadata_errors(fields, root, installed=False):
    errors = []
    name = fields.get('name')
    if not valid_string(name, 64) or name != "wails3-stable" or (installed and name != root.name) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name):
        errors.append('Invalid skill name')
    if not valid_string(fields.get('description'), 1024):
        errors.append('Invalid description length')
    if 'compatibility' in fields and not valid_string(fields['compatibility'], 500):
        errors.append('Invalid compatibility')
    if fields.get('license') != 'MIT':
        errors.append('Missing MIT license')
    errors.extend(check_license(root))
    if set(fields) - ALLOWED:
        errors.append('Unknown frontmatter fields')
    if 'allowed-tools' in fields and not valid_string(fields['allowed-tools'], 4096):
        errors.append('Invalid allowed-tools')
    return errors


def check_versions(fields, root):
    metadata = fields.get('metadata')
    required = {'author', 'version', 'wails-baseline', 'reviewed-date'}
    if not isinstance(metadata, dict) or not required <= set(metadata) or not all(isinstance(v, str) and v.strip() for v in metadata.values()):
        return ['Invalid or missing skill metadata']
    try:
        manifest = load_versions(root)
        expected = {'version': manifest['skill'], 'wails-baseline': manifest['wails'], 'reviewed-date': manifest['reviewed']}
        if any(metadata[key] != value for key, value in expected.items()):
            return ['Metadata differs from versions.json']
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return [f'Invalid versions.json: {exc}']
    return []


def check_metadata(root, installed=False):
    path = root / 'SKILL.md'
    if not path.is_file():
        return ['Missing SKILL.md']
    try:
        fields = frontmatter(path.read_text(encoding='utf-8'))
    except (yaml.YAMLError, ValueError) as exc:
        return [f'Invalid YAML: {exc}']
    return metadata_errors(fields, root, installed) + check_versions(fields, root)


def markdown_tokens(path):
    content = path.read_text(encoding='utf-8')
    if path.name == 'SKILL.md' and content.startswith('---\n'):
        content = content.split('---\n', 2)[-1]
    return MD.parse(content)


def links(path):
    for token in markdown_tokens(path):
        for child in token.children or []:
            if child.type in {'link_open', 'image'}:
                yield child.attrGet('href' if child.type == 'link_open' else 'src')


def anchors(path):
    result = set()
    tokens = markdown_tokens(path)
    for index, token in enumerate(tokens):
        if token.type != 'heading_open':
            continue
        heading = ''.join(child.content for child in tokens[index + 1].children or [] if child.type in {'text', 'code_inline'})
        base = re.sub(r'[^\w\- ]', '', heading.lower()).replace(' ', '-')
        slug, suffix = base, 1
        while slug in result:
            slug = f'{base}-{suffix}'
            suffix += 1
        result.add(slug)
    return result


def local_error(root, path, target):
    parsed = urlsplit(target)
    if parsed.scheme or parsed.netloc:
        return None
    dest = (path.parent / unquote(parsed.path)).resolve() if parsed.path else path.resolve()
    if not dest.is_relative_to(root.resolve()) or not dest.exists():
        return 'Broken or escaping local link'
    if parsed.fragment and dest.suffix.lower() == '.md' and unquote(parsed.fragment) not in anchors(dest):
        return 'Missing Markdown anchor'
    return None


def check_links(root):
    errors = []
    for path in sorted(root.rglob('*.md')):
        if set(path.relative_to(root).parts) & {'.acceptance-local', '.git', 'node_modules', 'runtime-check'}:
            continue
        for target in links(path):
            if target is None:
                continue
            error = local_error(root, path, target)
            if error:
                errors.append(f'{error}: {path.relative_to(root)}: {target}')
    return errors


def validate(root, installed=False, profile="full"):
    errors = check_metadata(root, installed) + check_links(root) + check_delivery(root, profile)
    if (root / 'SKILL.md').is_file():
        errors.extend(check_body(markdown_tokens(root / 'SKILL.md')))
    try:
        load_registry(root, load_versions(root)['wails'])
    except (OSError, ValueError, TypeError) as exc:
        errors.append(f'Invalid API registry or manifest: {exc}')
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--installed", action="store_true", help="Require installed directory name to match metadata")
    parser.add_argument("--profile", choices=("full", "skill"), default="full",
                        help="Full source delivery (default) or compact agent distribution")
    args = parser.parse_args()
    errors = validate(ROOT, installed=args.installed, profile=args.profile)
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        return 1
    print(f'PASS: {args.profile} profile — metadata, skill body, license, delivery, version manifest, API coverage and local links')
    return 0


if __name__ == '__main__':
    sys.exit(main())
