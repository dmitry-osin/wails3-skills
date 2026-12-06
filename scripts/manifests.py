"""Strict manifest contracts shared by validators and build tools."""
import json
import re
from datetime import date, datetime, timezone
from urllib.parse import urlsplit

SEMVER = r'(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)'
FIELDS = {'skill': SEMVER, 'wails': r'v3\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)',
          'runtime': SEMVER, 'go_min': SEMVER, 'go_ci': SEMVER,
          'node_ci': r'[1-9]\d*', 'node_min': r'[1-9]\d*', 'python_min': r'[1-9]\d*\.(?:0|[1-9]\d*)',
          'reviewed': r'\d{4}-\d{2}-\d{2}', 'typescript_ci': SEMVER}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'Duplicate JSON key: {key}')
        result[key] = value
    return result


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique_object)


def version_tuple(value):
    return tuple(map(int, value.split('.')))


def load_versions(root):
    data = read_json(root / 'versions.json')
    if not isinstance(data, dict) or set(data) != set(FIELDS):
        raise ValueError('versions.json: required exact field set')
    for key, pattern in FIELDS.items():
        if not isinstance(data[key], str) or not re.fullmatch(pattern, data[key]):
            raise ValueError(f'versions.json: invalid {key}')
    if date.fromisoformat(data['reviewed']) > datetime.now(timezone.utc).date():
        raise ValueError('Review date is in the future (UTC)')
    if data['runtime'] != data['wails'][1:]:
        raise ValueError('Runtime and Wails baseline differ')
    if int(data['node_min']) < 22 or int(data['node_ci']) < int(data['node_min']):
        raise ValueError('Node minimum or CI baseline is unsupported')
    if version_tuple(data['go_ci']) < version_tuple(data['go_min']):
        raise ValueError('Go CI version is below minimum')
    if version_tuple(data['go_min']) < (1, 26, 0) or version_tuple(data['python_min']) < (3, 10):
        raise ValueError('Toolchain minimum below supported baseline')
    return data


# Required API names are the reviewed v3.1.0 coverage contract, not just a count.
REQUIRED_APIS = frozenset({
    'application.New',
    'application.NewService',
    'application.NewServiceWithOptions',
    'ServiceOptions.Route',
    'ServiceOptions.MarshalError',
    'App.RegisterService',
    'App.Run',
    'WindowManager.NewWithOptions',
    'WindowManager.GetByName',
    'EventManager.Emit',
    'application.RegisterEvent',
    'EventManager.On',
    'application.InvokeAsync',
    'application.InvokeSync',
    'ServiceStartup',
    'ServiceShutdown',
    'MenuManager.New',
    'Menu.Add',
    'MenuItem.OnClick',
    'MenuManager.Set',
    'SystemTrayManager.New',
    'SystemTray.SetIcon',
    'SystemTray.SetMenu',
    'WebviewWindow.Show',
    'SingleInstanceOptions',
    'application.BundledAssetFileServer',
    'application.AssetFileServerFS',
    'GlobalShortcutManager.Register',
    'WindowEventContext.DropTargetDetails',
    'wails3 generate bindings -b',
    'wails3 generate bindings -ts',
    'wails3 generate bindings -d',
    'wails3 generate bindings -names',
    'WebviewWindowOptions.UseApplicationMenu',
    'WebviewWindowOptions.EnableFileDrop',
    'Menu.AddSubmenu',
    'ClipboardManager.SetText',
    'ClipboardManager.Text',
    'GlobalShortcutManager.Unregister',
    'WindowEventContext.DroppedFiles',
    'WebviewWindow.OnWindowEvent',
})


EVIDENCE = {'documentation; compilation not executed', 'documentation; CLI execution not performed'}


def validate_entry(entry, baseline):
    if not isinstance(entry, dict) or set(entry) != {'api', 'contract', 'source', 'evidence'}:
        raise ValueError('Invalid registry entry fields')
    if not all(isinstance(v, str) and v.strip() for v in entry.values()):
        raise ValueError('Registry entry requires nonempty strings')
    source = urlsplit(entry['source'])
    if source.scheme != 'https' or source.netloc != 'pkg.go.dev' or not source.path.startswith(f'/github.com/wailsapp/wails/v3@{baseline}/'):
        raise ValueError(f'Unpinned API source: {entry["api"]}')
    if entry['evidence'] not in EVIDENCE:
        raise ValueError(f'Invalid evidence: {entry["api"]}')


def load_registry(root, baseline):
    data = read_json(root / 'docs/api-registry.json')
    if not isinstance(data, dict) or set(data) != {'baseline', 'entries'} or data['baseline'] != baseline:
        raise ValueError('Invalid API registry baseline/schema')
    if not isinstance(data['entries'], list) or not data['entries']:
        raise ValueError('Empty API registry')
    seen = set()
    for entry in data['entries']:
        validate_entry(entry, baseline)
        if entry['api'] in seen:
            raise ValueError(f'Duplicate API: {entry["api"]}')
        seen.add(entry['api'])
    missing = REQUIRED_APIS - seen
    if missing:
        raise ValueError('Missing required APIs: ' + ', '.join(sorted(missing)))
    return data
