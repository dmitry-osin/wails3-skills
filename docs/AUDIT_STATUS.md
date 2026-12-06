# Wails 3 Stable Skill 1.3.1 — audit remediation

Status as of 2026-12-06. CLOSED means the stated documentation or local implementation defect was addressed and can be inspected/tested locally; PARTIAL means remediation exists but acceptance requires unavailable evidence or additional work. These are not assertions of native compatibility. All 87 findings have a disposition. P0 acceptance is not closed.

| ID | Priority | Status | Remediation / residual requirement |
|---|---|---|---|
| W3-001 | P0 | PARTIAL | v1.2.4 Windows both builds and basic native smoke passed; v1.3.0 retest, exhaustive smoke and other platforms remain. |
| W3-002 | P0 | PARTIAL | Topic matrix and snapshot utility; full upstream trees and commit SHA unavailable. |
| W3-003 | P0 | PARTIAL | Native matrix and example checks implemented; owner reports CI build passed after hotfixes, detailed final logs absent; native smoke manual. |
| W3-004 | P1 | CLOSED | versions.json, strict metadata cross-check, version policy. |
| W3-005 | P1 | CLOSED | Actual Windows CLI and Go module validation passed on pinned v3.1.0; npm runtime not used in the bundled example. |
| W3-006 | P1 | CLOSED | Safe YAML parser, duplicate-key rejection and strict schema regression tests. |
| W3-007 | P1 | CLOSED | Bindings error, serialization, context/cancellation guidance; native behavior tracked in W3-001. |
| W3-008 | P1 | CLOSED | HTTP service registration guidance and isolated handler tests; actual mount must be verified by users. |
| W3-009 | P1 | CLOSED | Manual build, generator flags, production/server/mcp tags, platform diagnostics. |
| W3-010 | P1 | CLOSED | Reflection exposure vs generated API, restricted service boundaries. |
| W3-011 | P1 | PARTIAL | v1.2.4 Windows five scans reported no findings; advisory review, native negative tests and other configurations remain. |
| W3-012 | P1 | CLOSED | Debug-only MCP workflow and shutdown/release isolation requirements. |
| W3-013 | P1 | CLOSED | Windows WebView2, DPI, GUI flags, child process policy, DLL/Registry/UAC and packaging notes. |
| W3-014 | P2 | CLOSED | Lifecycle and shutdown/resource ownership reference. |
| W3-015 | P2 | CLOSED | Thread-affinity and dispatch reference. |
| W3-016 | P2 | CLOSED | v1.2.4 owner Debug cancellation smoke passed all reported variants; deeper backend cleanup and platform coverage tracked in W3-001/W3-041. |
| W3-017 | P2 | CLOSED | Emit cancellation and event routing guidance, stale progress filtering. |
| W3-018 | P2 | PARTIAL | v1.2.4 preview opens and menu works; concurrent multi-window jobs and close/reopen isolation not fully confirmed. |
| W3-019 | P2 | PARTIAL | v1.2.4 application menu and tray icon confirmed; tray Show/Quit and revised default need recheck. |
| W3-020 | P2 | CLOSED | Single-instance configuration and validation guidance. |
| W3-021 | P2 | CLOSED | v1.2.4 owner confirmed clipboard copy/length, file drop and foreground/background shortcut/unregister; broader negative cases remain W3-001. |
| W3-022 | P2 | CLOSED | Asset handler/SPA/API route guidance. |
| W3-023 | P2 | CLOSED | Bounded streaming, pagination and backpressure policy. |
| W3-024 | P2 | CLOSED | Separate Windows, Linux, macOS references. |
| W3-025 | P2 | CLOSED | Profiling, memory, bounded telemetry and measurement guidance. |
| W3-026 | P2 | CLOSED | Packaging, updater, data preservation and rollback guidance. |
| W3-027 | P2 | PARTIAL | Ten evaluation prompts and rubric, corpus validation; actual agent runs not performed. |
| W3-028 | P3 | CLOSED | Python 3.10+ and explicit dependencies. |
| W3-029 | P3 | CLOSED | CommonMark inline/reference links and heading anchors; GitHub-style heading slug subset, not raw HTML anchors. |
| W3-030 | P3 | PARTIAL | Expanded URL collector and manual CI workflow; network check unavailable. |
| W3-031 | P3 | CLOSED | Machine-readable API registry with strict validation and negative tests. |
| W3-032 | P3 | CLOSED | Changelog, acceptance gates, and explicit status matrix. |
| W3-033 | P1 | CLOSED | Owner v1.2.4 confirmed Windows application menu and preview; other platforms tracked in W3-003. |
| W3-034 | P1 | CLOSED | Exact origin validation, mandatory skill/license/reference paths, immutable commit tree, blob hashes and regression tests; real upstream comparison tracked separately in W3-002. |
| W3-035 | P1 | CLOSED | Strict manifest field/type/version/date/coherence and duplicate-key validation; negative tests. |
| W3-036 | P1 | CLOSED | Exact executable Go build information; wrong path, beta, replacement and ambiguous text rejected by tests. Real CLI run remains W3-005. |
| W3-037 | P1 | PARTIAL | v1.2.4 frozen locks verified unchanged; explicit owner approval remains pending. |
| W3-038 | P1 | CLOSED | Generate, vet and test both tag configurations; mock command-contract tests pass. Real compilation remains W3-001/W3-003. |
| W3-039 | P1 | PARTIAL | v1.2.4 all five Windows scans including TypeScript passed; other OSes and native IPC review remain. |
| W3-040 | P2 | CLOSED | Independent greet/work status and stale greeting suppression; frontend regression tests pass. |
| W3-041 | P2 | PARTIAL | v1.2.4 owner confirmed close during work; backend instrumentation and multi-window teardown remain unverified. |
| W3-042 | P2 | CLOSED | Strict registry schema, baseline, unique API, pinned source and evidence validation; negative tests. |
| W3-043 | P2 | CLOSED | Actual concurrent Work calls exercise capacity, duplicates, cancellation and release with race detector. |
| W3-044 | P2 | CLOSED | External source collection now includes plain URLs and JSON; regression test passes. Network validation remains W3-030. |

| W3-045 | P1 | CLOSED | Lifecycle guidance requires rollback in failing startup and keeps shared dependencies alive through consumer shutdown; versioned API reviewed. |
| W3-046 | P1 | CLOSED | Require each of nine instructional sections with prose/list content; metadata-only and headings-only regressions. |
| W3-047 | P1 | CLOSED | Required delivery file contract and static Go module baseline check; missing/empty source, prerelease, replacement and old Go directive rejected. |
| W3-048 | P1 | PARTIAL | Three-platform security matrix with matching native CGO profile; Windows v1.2.4 scans passed; revised CI not executed. |
| W3-049 | P2 | CLOSED | Require all 41 reviewed API identities, not merely entry count; truncation and same-count substitution rejected. |
| W3-050 | P2 | CLOSED | Verify MIT terms and retained attribution; empty or altered license rejected. |
| W3-051 | P2 | CLOSED | Reject review dates later than current UTC date; future-date regression. |
| W3-052 | P2 | CLOSED | Actual Node major and exact TypeScript version checks before example tests/builds; mismatch/prerelease fixtures and local real-tool check. |

| W3-053 | P1 | CLOSED | Actual Windows v1.2.2 inventory and independent stage reporting ran to completion despite failures. |
| W3-054 | P1 | CLOSED | v1.2.3 and v1.2.4 actual Windows TypeScript npm ci tool-lock installation and typecheck passed. |
| W3-055 | P2 | CLOSED | Node 26.14.0 actually passed frontend unit tests and independent typecheck on Windows. |
| W3-056 | P1 | CLOSED | Race prerequisites only gate the race stage; independent native/pure Go/frontend stages have explicit dependencies; mocked orchestration tested. |
| W3-057 | P2 | CLOSED | Real GCC UCRT64 16.2.0 target/library and independent Go race tests passed on Windows. |
| W3-058 | P1 | CLOSED | Child-only environment, CGO=0 native and CGO=1 race, no persistent Go configuration; isolation regression passes. |
| W3-059 | P2 | CLOSED | v1.2.3 Python 3.15.2 pure-Python PyYAML installation and validation succeeded on Windows. |
| W3-060 | P1 | CLOSED | Actual Windows report shows independent Go/frontend/security stages continued after Python dependency failure. |
| W3-061 | P2 | PARTIAL | Reuse exact CLI build info or install into isolated GOBIN; match/mismatch tests pass; live installation pending. |
| W3-062 | P2 | CLOSED | Actual Windows report complete; revised report cleanup and Python counts tracked separately. |

| W3-063 | P1 | CLOSED | Source validation independent of folder name; explicit installed mode checks directory. Regression passed. |
| W3-064 | P1 | CLOSED | Explicit approval of exact SHA256 Go lock digests persists locally, changed bytes invalidate, missing locks cannot be approved. Regressions passed. |
| W3-065 | P1 | PARTIAL | Windows CGO=0 and Linux/macOS CGO=1 for native build and scan; race separately CGO=1. Owner reports successful CI build, detailed runner evidence absent. |
| W3-066 | P2 | CLOSED | v1.2.3 Windows TypeScript npm ci and npm audit succeeded. |
| W3-067 | P2 | PARTIAL | Bounded subprocess execution, targeted process-tree termination on timeout, no new Windows console; Windows behavior and detached descendants not verified. |
| W3-068 | P2 | CLOSED | Machine-readable Python counts, skip/fail counts visible, empty runs fail. Regression passed. |
| W3-069 | P1 | CLOSED | v1.2.3 Windows Python 3.15.2 installed PyYAML pure-Python wheel without MSVC. |
| W3-070 | P1 | CLOSED | v1.2.3 strict native frontend typecheck and both Windows builds passed; v1.2.4 unchanged bindings typecheck locally. |
| W3-071 | P2 | CLOSED | v1.2.3 Windows report uses selected npm.cmd 12.2.3 consistently. |
| W3-072 | P3 | CLOSED | ANSI/OSC control sequences stripped in reports, no-color hint to doctor; regression passed. |

| W3-073 | P1 | CLOSED | v1.2.4 owner Debug smoke confirmed Cancel stops progress, rerun and absence of 422/unhandled rejection in reported cases. |
| W3-074 | P1 | CLOSED | Seven actual upstream runtime-module tests, including isolated old failure reproduction; native pipeline gates builds on them. Not real WebView IPC. |
| W3-075 | P3 | CLOSED | v1.2.4 owner Debug smoke confirmed favicon 404 absent. |
| W3-076 | P3 | CLOSED | v1.2.4 owner Debug smoke confirmed optional custom.js 404 absent; exact middleware forwarding unit-tested. |
| W3-077 | P1 | CLOSED | Skill, references and smoke protocol explain expected cancellation, early registration race, error preservation and actual runtime tests. |
| W3-078 | P1 | PARTIAL | v1.2.4 owner Debug early/during/late/repeated cancellation and restart passed; exact backend timing/cleanup and full Production smoke remain. |

| W3-079 | P1 | CLOSED | Tray icon appeared with CGO=0/1 GUI builds when environment was inherited; no Wails registration defect established. |
| W3-080 | P2 | PARTIAL | WebView2 shutdown warning 1412 observed; document and verify repeated process exit, especially with tray. |
| W3-081 | P2 | PARTIAL | Windows tray default and explicit override implemented/tested in pure Go; Explorer and menu smoke for v1.3.0 pending. |
| W3-082 | P3 | CLOSED | Shortcut chord and verification message implemented and unit-tested; actual new UI remains a release smoke check. |
| W3-083 | P2 | CLOSED | Explicit light theme in source and seed assets; static regression and browser palette verification. Windows visual retest pending. |

| W3-084 | P1 | PARTIAL | CI Go pin updated to 1.26.11 after Go standard-library security annotations; owner reported successful subsequent build, full scanner logs not supplied. |
| W3-085 | P1 | CLOSED | Canonical LF locks and native child output capture; four regression tests added, owner reported successful build after patch. |
| W3-086 | P2 | CLOSED | Explicit full/skill profiles preserve common content, verify required files and local links, and exclude maintenance-only paths. |
| W3-087 | P2 | PARTIAL | Validated release archives and tagged workflow implemented; actual GitHub Release upload remains unexecuted in authoring environment. |

67 CLOSED, 20 PARTIAL; these are issue dispositions, not a native acceptance count. No production-ready claim. See [acceptance criteria](ACCEPTANCE_CRITERIA.md), [upstream traceability](UPSTREAM_TRACEABILITY.md), [API compatibility](API_COMPATIBILITY.md), [security](SECURITY_ADVISORIES.md), and [test evidence](TEST_RESULTS.md). The [Windows acceptance instructions](WINDOWS_ACCEPTANCE.md) describe the runner.
