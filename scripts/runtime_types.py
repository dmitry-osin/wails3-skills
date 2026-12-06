"""Recover declarations for the pinned bundled runtime from its debug source map."""
import base64
import binascii
import json
import re
import shutil

SOURCE_PREFIX = '/@wailsio/runtime/src/'
REQUIRED = {'index.ts', 'events.ts', 'calls.ts', 'cancellable.ts', 'create.ts', 'runtime.ts'}


def runtime_sources(debug):
    text = debug.read_text(encoding='utf-8')
    match = re.search(r'(?m)^//[#@]\s*sourceMappingURL=data:application/json(?:;charset=[\w-]+)?;base64,([^\s]+)\s*$', text)
    if not match:
        raise ValueError('Bundled debug runtime has no inline source map')
    try:
        data = json.loads(base64.b64decode(match[1], validate=True))
    except (ValueError, binascii.Error) as exc:
        raise ValueError('Invalid runtime source map') from exc
    if not isinstance(data, dict) or data.get('version') != 3:
        raise ValueError('Unsupported runtime source map')
    names, contents = data.get('sources'), data.get('sourcesContent')
    if not isinstance(names, list) or not isinstance(contents, list) or len(names) != len(contents):
        raise ValueError('Runtime source map lacks matching sourcesContent')
    result = {}
    for name, content in zip(names, contents):
        if not isinstance(name, str) or SOURCE_PREFIX not in name:
            continue
        leaf = name.split(SOURCE_PREFIX, 1)[1]
        if not re.fullmatch(r'[A-Za-z0-9_]+\.ts', leaf) or not isinstance(content, str) or not content.strip() or leaf in result:
            raise ValueError(f'Unexpected runtime source: {name}')
        result[leaf] = content
    if not REQUIRED <= result.keys():
        raise ValueError('Incomplete bundled runtime source map: ' + ', '.join(sorted(REQUIRED - result.keys())))
    return result


def extract_runtime(runtime):
    sources = runtime_sources(runtime / 'runtime-debug.js')
    source_dir = runtime / 'source'
    types_dir = runtime / 'types'
    for folder in (source_dir, types_dir):
        if folder.exists():
            shutil.rmtree(folder)
        folder.mkdir()
    for name, content in sources.items():
        (source_dir / name).write_text(content, encoding='utf-8')
    return [str(source_dir / name) for name in sorted(sources)]


def declaration_command(runtime):
    sources = extract_runtime(runtime)
    # Declaration-only extraction of upstream source; the application check remains strict.
    return ['tsc', '--noCheck', '--declaration', '--emitDeclarationOnly', '--module', 'ESNext',
            '--moduleResolution', 'Bundler', '--target', 'ES2022', '--strict',
            '--outDir', str(runtime / 'types'), *sources]


def integration_command(runtime):
    # Compile only the original runtime modules and their imports, not the DOM entry.
    return ['tsc', '--noCheck', '--module', 'ESNext', '--moduleResolution', 'Bundler',
            '--target', 'ES2022', '--outDir', str(runtime / 'integration'),
            str(runtime / 'source/calls.ts')]
