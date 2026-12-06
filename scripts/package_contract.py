"""Local delivery checks; no dependency resolution or native toolchain required."""
import re
from manifests import load_versions, version_tuple

# Exact source allowlist: generated assets, binaries and local caches are never shipped.
# Both profiles retain actual Go and npm locks.
REQUIRED_FILES = (
    '.gitattributes',
    '.gitignore',
    '.github/workflows/external-links.yml',
    '.github/workflows/release.yml',
    '.github/workflows/native-build.yml',
    '.github/workflows/security.yml',
    '.github/workflows/validate.yml',
    'CHANGELOG.md',
    'LICENSE',
    'README.md',
    'SKILL.md',
    'docs/ACCEPTANCE_CRITERIA.md',
    'docs/DISTRIBUTIONS.md',
    'docs/native-readiness.txt',
    'docs/test-results.txt',
    'docs/AUDIT_STATUS.md',
    'docs/API_COMPATIBILITY.md',
    'docs/TEST_RESULTS.md',
    'docs/KNOWN_ISSUES.md',
    'docs/NATIVE_SMOKE.md',
    'docs/NATIVE_ARTIFACT_EVIDENCE.md',
    'docs/WINDOWS_NATIVE_EVIDENCE_v1.2.3.md',
    'docs/WINDOWS_NATIVE_EVIDENCE_v1.2.4.md',
    'tests/test_release_ui.py',
    'examples/desktop/internal/desktopconfig/config.go',
    'examples/desktop/internal/desktopconfig/config_test.go',
    'tests/test_runtime_fix.py',
    'docs/SECURITY_ADVISORIES.md',
    'docs/SECURITY_GATE.md',
    'docs/UPSTREAM_TRACEABILITY.md',
    'docs/WINDOWS_ACCEPTANCE.md',
    'docs/api-registry.json',
    'examples/desktop/.gitignore',
    'examples/desktop/README.md',
    'examples/desktop/Taskfile.yml',
    'examples/desktop/frontend/package-lock.json',
    'examples/desktop/frontend/package.json',
    'examples/desktop/frontend/src/app.js',
    'examples/desktop/frontend/src/favicon.ico',
    'examples/desktop/frontend/integration/runtime.mjs',
    'examples/desktop/internal/assets/optional.go',
    'examples/desktop/internal/assets/optional_test.go',
    'examples/desktop/frontend/src/controller.js',
    'examples/desktop/frontend/src/index.html',
    'examples/desktop/frontend/src/style.css',
    'examples/desktop/frontend/src/view.js',
    'examples/desktop/frontend/tests/controller.test.js',
    'examples/desktop/frontend/tests/view.test.js',
    'examples/desktop/frontend/tsconfig.json',
    'examples/desktop/frontend/tsconfig.local.json',
    'examples/desktop/go.mod',
    'examples/desktop/go.sum',
    'examples/desktop/internal/report/report.go',
    'examples/desktop/internal/report/report_test.go',
    'examples/desktop/internal/service/service.go',
    'examples/desktop/internal/service/service_test.go',
    'examples/desktop/main.go',
    'examples/desktop/tray.png',
    'references/application.md',
    'references/assets-http.md',
    'references/bindings.md',
    'references/building.md',
    'references/concurrency.md',
    'references/debugging-mcp.md',
    'references/desktop-integration.md',
    'references/events.md',
    'references/lifecycle.md',
    'references/menus-tray.md',
    'references/migration.md',
    'references/native-ui.md',
    'references/packaging.md',
    'references/performance.md',
    'references/platforms/linux.md',
    'references/platforms/macos.md',
    'references/platforms/windows.md',
    'references/security.md',
    'references/sources.md',
    'references/testing.md',
    'references/windows.md',
    'requirements-dev.txt',
    'scripts/build_release.py',
    'scripts/acceptance.ps1',
    'scripts/acceptance.py',
    'scripts/runtime_types.py',
    'scripts/process_tools.py',
    'scripts/run_regressions.py',
    'scripts/lock_approval.py',
    'scripts/frontend-tools/package.json',
    'scripts/frontend-tools/package-lock.json',
    'tests/test_distributions.py',
    'tests/test_ci_tidy.py',
    'tests/test_environment_acceptance.py',
    'tests/test_native_artifact_regressions.py',
    'scripts/check_links.py',
    'scripts/manifests.py',
    'scripts/package_contract.py',
    'scripts/upstream_snapshot.py',
    'scripts/validate_skill.py',
    'scripts/verify_examples.py',
    'scripts/verify_versions.py',
    'tests/evaluations/cases.json',
    'tests/evaluations/README.md',
    'tests/test_acceptance_regressions.py',
    'tests/test_audit_regressions.py',
    'tests/test_eval_cases.py',
    'tests/test_strict_validation.py',
    'tests/test_validate_skill.py',
    'versions.json',
)
# Maintenance-only paths are excluded from the installed skill, not from source.
# Retain README, technical evidence, all references, and the standalone example.
MAINTENANCE_FILES = frozenset({
    'CHANGELOG.md',
    'docs/native-readiness.txt',
    'docs/test-results.txt',
    'scripts/acceptance.ps1',
    'scripts/acceptance.py',
    'scripts/build_release.py',
    'scripts/check_links.py',
    'scripts/lock_approval.py',
    'scripts/run_regressions.py',
    'scripts/upstream_snapshot.py',
})


def delivery_files(profile):
    if profile == 'full':
        return REQUIRED_FILES
    if profile != 'skill':
        raise ValueError(f'Unknown delivery profile: {profile}')
    return tuple(name for name in REQUIRED_FILES
                 if name not in MAINTENANCE_FILES and not name.startswith(('.github/', 'tests/')))


REQUIRED_SECTIONS = (
    'Inspect before changing',
    'Establish the toolchain',
    'Design the boundary',
    'Services and frontend contracts',
    'Native UI and events',
    'Security and reliability',
    'Build and verify',
    'Handoff and maintenance',
    'Route detailed work to the relevant reference',
)
MIT_TERMS = """Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""


def check_license(root):
    path = root / 'LICENSE'
    if not path.is_file():
        return ['Missing MIT license']
    text = path.read_text(encoding='utf-8')
    normalized = ' '.join(text.split())
    notices = ('Dmitry Osin', 'Steve Francia', 'John Deatherage (@coversheets)')
    if not text.startswith('MIT License') or not all(n in text for n in notices):
        return ['Invalid MIT license header or missing attribution']
    if not normalized.endswith(' '.join(MIT_TERMS.split())):
        return ['Incomplete or altered MIT license terms']
    return []


def check_body(tokens):
    sections = {}
    current = None
    for index, token in enumerate(tokens):
        if token.type == 'heading_open' and token.tag == 'h2':
            current = re.sub(r'^\d+\.\s+', '', tokens[index + 1].content)
            sections[current] = []
        if current and token.type == 'inline' and tokens[index - 1].type != 'heading_open':
            sections[current].append(token.content)
    errors = []
    for name in REQUIRED_SECTIONS:
        # Require prose or list instructions, not merely a heading or fenced code.
        if not any(re.search(r'[A-Za-z]{3,}\s+[A-Za-z]{3,}', text) for text in sections.get(name, [])):
            errors.append(f'Missing instruction section: {name}')
    return errors


def module_errors(path, expected):
    # Inspect the declared module without invoking Go or downloading dependencies.
    content = re.sub(r'//[^\n]*', '', path.read_text(encoding='utf-8'))
    module = 'github.com/wailsapp/wails/v3'
    requirements = []
    for line in re.findall(r'(?m)^\s*require\s*\(([^)]*)\)', content):
        requirements.extend(line.splitlines())
    requirements.extend(re.findall(r'(?m)^\s*require[ \t]+([^\n(]+)$', content))
    versions = [parts[1:] for line in requirements if (parts := line.split()) and parts[0] == module]
    errors = []
    if versions != [[expected['wails']]]:
        errors.append('Example go.mod Wails requirement differs from stable baseline')
    if re.search(r'(?m)^\s*replace(?:\s|\()', content):
        errors.append('Example go.mod replacements are not allowed')
    go = re.findall(r'(?m)^\s*go[ \t]+(\d+\.\d+(?:\.\d+)?)\s*$', content)
    if len(go) != 1 or version_tuple(go[0] + ('.0' if go[0].count('.') == 1 else '')) < version_tuple(expected['go_min']):
        errors.append('Example go.mod Go directive below baseline or missing')
    return errors


def check_delivery(root, profile="full"):
    errors = [f'Missing or empty delivery file: {name}' for name in delivery_files(profile)
              if not (root / name).is_file() or not (root / name).stat().st_size]
    try:
        errors.extend(module_errors(root / 'examples/desktop/go.mod', load_versions(root)))
    except (OSError, ValueError, TypeError) as exc:
        errors.append(f'Cannot verify example version: {exc}')
    return errors
