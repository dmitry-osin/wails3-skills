# Local test evidence — v1.3.1

Authoring environment: Linux amd64, Python 3.13.5, Go 1.23.2, Node 22.16.0, TypeScript 5.8.3. Both previously delivered CI fixes are included (Go 1.26.11, LF dependency locks, native subprocess output capture). The owner reported successful CI compilation after applying those fixes; the final runner logs were not supplied. Native application source and all four dependency locks are unchanged from v1.3.0.

| Check | Result |
|---|---|
| Python regression suite | 136 passed, zero skipped (124 prior + 12 distribution tests) |
| Full and compact profile validation | PASS, including CLI after extraction |
| Archive membership, byte equality, SHA-256, deterministic rerun, failure on missing/symlink/unsafe paths | PASS |
| Exclusion of local secrets, generated assets, binaries and development caches | PASS |
| Installed script import paths and example asset generation from application working directory | PASS |
| Release Bash syntax and simulated GitHub CLI upload | PASS: new, matching, partial and conflicting assets |
| Independent Go packages with race detector and vet | PASS |
| Node unit tests | 14 passed |
| Independent strict TypeScript | PASS |

No new native Wails build, real GitHub asset upload or live dependency scan was executed in the authoring environment. The local Go version is below the Wails minimum. The new release packaging workflow does not substitute for the existing native/security gates. See [distribution profiles](DISTRIBUTIONS.md) and [audit status](AUDIT_STATUS.md).

## Previous local evidence (v1.3.0)

Authoring environment: Linux amd64, Python 3.13.5, Go 1.23.2, Node 22.16.0, TypeScript 5.8.3, Chromium 144.0.7559.96. The prior owner Windows acceptance and GUI results belong to [v1.2.4](WINDOWS_NATIVE_EVIDENCE_v1.2.4.md), not the changed release.

| Check | Result |
|---|---|
| Python regression suite | 120 passed, zero skipped |
| Independent Go packages | 14 top-level tests, 12 subtests passed with race detector; vet passed |
| Independent Node suite | 14 passed |
| Actual upstream runtime contract suite | 7 passed with controlled transport |
| TypeScript independent logic | PASS |
| Full strict TypeScript with original owner-generated Debug bindings | PASS |
| Actual HTML/CSS computed styles in Chromium | PASS, four combinations: light/dark × 760×540/560×460 |
| Source and installed-mode validator | PASS |
| Native-only preflight | BLOCKED: Go 1.23.2 below minimum |

155 top-level Python/Go/Node/runtime tests passed; the 12 Go subtests are not counted again. The two new top-level Go tests cover tray defaults/overrides and shortcut messages, and two new Python regressions cover explicit light colors and asset copying. Browser checks use the actual HTML and CSS (scripts excluded) and verify black text, white canvas and enabled controls, disabled state, focus outline and no horizontal overflow in both viewport sizes and preferred color schemes. This is not a Windows WebView2 test. Runtime tests and strict TypeScript use the original owner-supplied runtime and bindings in a temporary directory, not generated substitutes. No generated output is shipped apart from the source-matching seed assets.

All four dependency locks are byte-identical to v1.2.4; no explicit Go lock approval is shipped. Rebuild and recheck the altered v1.3.0 native application on Windows, including actual tray actions and the light theme. The authoring environment did not execute CI, fresh network audits, native Windows/macOS/Linux builds or real-agent evaluations. Refer to [audit status](AUDIT_STATUS.md) and [acceptance criteria](ACCEPTANCE_CRITERIA.md).

## Previous local evidence (v1.2.4)

Linux amd64, Python 3.13.5, Go 1.23.2, Node 22.16.0, TypeScript 5.8.3. See the historical records below. Historical Windows v1.2.3 evidence is recorded [separately](WINDOWS_NATIVE_EVIDENCE_v1.2.3.md).

| Check | Result |
|---|---|
| Python regression suite | 118 passed, zero skipped |
| Independent Go packages | 12 tests passed with race detector; vet passed |
| Independent Node suite | 14 tests passed |
| Actual upstream runtime contract suite | 7 tests passed (controlled transport, not native IPC) |
| TypeScript independent logic | PASS |
| Full strict TypeScript with owner-generated debug bindings | PASS |
| Delivery/metadata/local links | PASS |

151 unit and runtime contract tests passed in this environment. The upstream runtime tests use original source modules extracted from the owner's actual Wails 3.1.0 debug bundle, transpiled separately with TypeScript 5.8.3. The old late `context canceled` rejection was reproduced in a child process with a strict unhandled rejection policy; the corrected late resolution, cancel and real-error scenarios passed without global rejection handlers. Neither bindings nor upstream runtime source were edited. The full strict frontend check uses the original bindings because the Go public method signatures are unchanged; generated bindings are not shipped. The two optional asset middleware tests confirm exact HEAD handling and forwarding; the asset-copy regression verifies the ICO.

The local Go toolchain remains below the Wails minimum. No revised native build, WebView IPC, Windows/other OS smoke, CI, vulnerability scan, or real agent evaluation ran here. The runtime contract tests simulate transport responses, not actual HTTP or context propagation. The Windows v1.2.3 report is historical: all 27 automatic checks passed (exit 2, unapproved locks), Debug smoke demonstrated the cancellation failure; Production GUI and other native functions are unverified. Wails v3.1.0 and exact Go locks remain unchanged; no approval distributed.

## Previous local evidence (v1.2.3)

Host Linux amd64, Python 3.13.5, Go 1.23.2, Node 22.16.0, TypeScript 5.8.3. See the historical logs `test-results.txt` and `native-readiness.txt` in the full distribution, and [Windows artifact evidence](NATIVE_ARTIFACT_EVIDENCE.md) for precise evidence.

- 115 Python tests passed (20 added regressions); 7 independent Go tests passed with race detector; 9 Node tests passed: 131 unit tests in total. Go vet, independent TypeScript, manifest, YAML and link validation passed.
- Real owner-generated Wails 3.1.0 debug runtime and bindings reproduced four TS2339 errors in v1.2.2. Emission of upstream declarations from the actual embedded source map and strict application typecheck passed after correction. Two intentional negative type probes were correctly rejected (TS2322 and TS2345). The original bindings were not edited.
- Candidate Go lock files were copied from the owner-provided archive and their SHA256 digests match the Windows report. No fake checksums or bindings are included. The owner's v1.2.2 `go mod verify` and `go mod tidy -diff` passed; these checks have not been independently repeated here.
- The TypeScript tool lockfile uses the exact registry metadata and integrity for 5.8.3. Offline npm ci could not download the package because it is not cached; the registry was inaccessible in the authoring environment. New TypeScript tool install/audit still requires a network-enabled rerun.
- Native-only preflight still rejects local Go 1.23.2. Actual revised Windows acceptance, PyYAML 3.15.2 installation, Windows process tree cleanup, npm wrapper consistency, production bindings, full compilation, smoke, revised security scans, Linux/macOS, upstream comparison and actual agent evaluations remain pending. The v1.2.2 Windows results are historical evidence, not a pass of v1.2.3.

See [audit status](AUDIT_STATUS.md), [Windows acceptance](WINDOWS_ACCEPTANCE.md) and [native smoke](NATIVE_SMOKE.md) for precise acceptance requirements.
