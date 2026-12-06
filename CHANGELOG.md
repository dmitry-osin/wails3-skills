# Changelog

## 1.3.1 — 2026-12-06 (release distributions)

- Carry forward both CI hotfixes: pin Go 1.26.11, preserve canonical LF dependency locks, capture native subprocess diagnostics.
- Add two explicit delivery profiles: full source for maintainers and compact installable Agent Skill, with a shared allowlist and separate validation.
- Build verified deterministic ZIPs with SHA-256 checksums; exclude generated assets, binaries, local caches, Git metadata and maintenance-only files from the compact profile.
- Add release packaging to validation CI and a tagged-release upload workflow; verify existing assets instead of overwriting them.
- Retain all source examples, technical references, version pins and four dependency lock files. No native application code changes.

## 1.3.0 — 2026-12-06 (Windows Validated Release)

- Preserve the v1.2.4 Windows-tested foundation and all previous delivery paths; pin Wails v3.1.0 and retain exact dependency locks.
- Set a deterministic light theme: white canvas and black text, explicit input/button colors and light color scheme in HTML/CSS (W3-083).
- Enable the demo tray by default on Windows, retain explicit 0/1 override and opt-in elsewhere; document shell environment inheritance (W3-079/081).
- Show the actual shortcut combination and request verification rather than suggesting a mandatory Windows approval dialog (W3-082).
- Record owner-provided Windows automation and smoke evidence, including the observed shutdown warning (W3-080); retain pending security, approval, tray actions and other-platform gates.
- Add UI and tray configuration regressions; no Wails API changes or generated binding edits. Native v1.3.0 recheck remains pending.

## 1.2.4 — 2026-12-06 (native runtime correction)

- W3-073–078: distinguish expected cancellation from actual errors, queue early cancel until registration evidence, avoid duplicate cancellation and stale updates; verify real pinned runtime with a controlled transport.
- Add embedded favicon and a narrow desktop-only HEAD probe middleware; leave IPC routing and GET custom.js unchanged.
- Record v1.2.3 owner Windows evidence and update native smoke. Preserve Wails 3.1.0 and exact Go locks. Revised native builds and GUI smoke remain pending.

## 1.2.3 — 2026-12-06 (Windows acceptance correction)

- W3-063–072: source-vs-installed validation, persistent explicit Go lock approval, aligned CGO profiles, pinned TypeScript tool lock, targeted timeout cleanup, explicit Python test counts, pure-Python PyYAML installation, selected npm wrapper and cleaned logs.
- Import the real generated events index and emit upstream declarations from the bundled debug runtime source map before strict application type checking. Verified with the owner’s actual generated debug artifacts and negative type probes.
- Include the exact Go lock files from the Windows bootstrap, with recorded provenance and pending approval. Preserve the v3.1.0 baseline. Native rebuild, revised Windows runner, production generation and manual smoke remain pending.

## 1.2.2 — 2026-12-05 (environment compatibility candidate)

- W3-053–062: collect tool inventory, isolate pinned TypeScript and Wails CLI, accept newer stable Node majors subject to actual checks, detect MinGW and scope CGO to race tests.
- Run independent stages with PASS/FAIL/BLOCKED/SKIPPED reporting, isolated Python environments, strict lock snapshots and provisional bootstrap status. Preserve caller environment.
- Preserve the Wails v3.1.0 baseline, CI pins, existing examples and all earlier files. Windows runtime, Node 26 and Python 3.15 remain pending real execution.

## 1.2.1 — 2026-12-05 (acceptance candidate)

- W3-045–052: clarify startup rollback and dependency shutdown order; enforce instructional body, required delivery, module baseline, API identity coverage, MIT terms and current review dates.
- Validate actual frontend tools; build both debug and production; expand native Go security scans to all three target OSes.
- Add Windows acceptance wrapper with an isolated tool directory, logs, lock hashes and explicit provisional bootstrap status. No global updates or OS changes.
- Native compile, smoke, live scanners, CI and upstream comparison remain unverified; see audit and acceptance documents.

## 1.0.0 — 2026-12-05

- Stable v3.1.0 baseline replaces alpha/beta defaults; Go 1.26 minimum.
- Preserves useful source-skill concepts while separating v2 migration from normal v3 development.
- Adds stable-only policy, dependency alignment, GTK4 baseline, experimental feature gates, service boundary and testing, security and packaging guidance.
- Adds references, structural validator and tests; no claim of native compilation or full repository diff.

## 1.2.0 — 2026-12-05 (implementation candidate)

- W3-033–044 remediation: explicit menu inheritance, strict manifests and API registry, exact CLI build information, immutable upstream inventory, frozen verification and separate bootstrap, tag-aligned CI and dependency security checks.
- Separate frontend states, stale-result suppression, window disposal cancellation and concurrent service regression tests.
- Add native clipboard, file-drop and global-shortcut source examples; record upstream issues #6645 and #6640 with separate meanings.
- Real native compile, locks, full upstream comparison, security scans and agent runs remain unverified. Missing Go locks deliberately fail the strict CI path.

## 1.1.0 — 2026-12-05 (implementation candidate)

- Preserve all v1.0.0 files and MIT attribution; extend the main skill and topic references.
- Introduce stable version manifest, strict YAML and CommonMark link validation, negative tests and version inspection.
- Restore and extend guidance on generator errors, HTTP services, build tags, MCP and native platform behavior.
- Add integrated source project with bounded cancellable work, typed events, native menu/preview, optional tray, isolated HTTP tests, dependency-free frontend, package lock and Taskfile.
- Add native compilation CI, local verification scripts, external-link workflow and an agent evaluation corpus.
- Add topic-level upstream traceability, versioned API register, security advisory ranges, 32-finding disposition and acceptance gates.
- Not a production-ready release: native compile/IPC, immutable upstream comparison, complete dependency freeze and actual agent evaluation are still pending. See docs/AUDIT_STATUS.md and docs/TEST_RESULTS.md.
