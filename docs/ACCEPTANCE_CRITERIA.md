# Acceptance criteria

A source distribution of the skill may be released with explicit limitations. Do not claim a native platform or production application is accepted without corresponding evidence. An automated compilation is not a native desktop smoke test. Use version manifest and exact dependencies.

| Gate | Expected evidence |
|---|---|
| Structure | Full and skill profile validation, all Python regression tests, exact ZIP membership and checksums pass |
| Upstream | both immutable commit IDs, file-level matrix, licenses and decisions |
| API | versioned source evidence plus generated bindings and real compile |
| Versions | CLI, effective module, Go, Node, TypeScript and npm runtime or bundled delivery checked |
| Dependency freeze | reviewed go.mod/go.sum; `--native` refuses absent or changed locks; lockfile for npm where used |
| Pure service | race, validation, cancellation, capacity, HTTP handler tests |
| Frontend | unit tests, pinned runtime cancellation suite, generated output typecheck, no missing imports |
| Native matrix | Windows, Linux and macOS compile with target prerequisites |
| Native smoke | launch actual window, bindings success/error, progress/cancel, menu, preview window, tray and default/override behavior, clipboard, file drop, shortcut, quit and resource cleanup |
| Security | advisory review, security.yml dependency scans on every target OS, IPC capability review, no untrusted frames, no dev/MCP surface in release |
| Packaging | installer/bundle launch, upgrade/rollback and user-data preservation for product targets |
| Agent evaluations | run every case against a real agent, collect answer, tool evidence and rubric |
| Release | review all W3-001 through W3-087 findings and record remaining blockers rather than claiming pass |

Native smoke records should contain OS/architecture, WebView version, commands, result, artifact SHA256, logs and manual scenarios. CI workflows compile but do not perform GUI smoke or installers. No network install or execution is implied by installing the skill itself.

Use the [native smoke protocol](NATIVE_SMOKE.md) and [security gate](SECURITY_GATE.md). A bootstrap workflow run is dependency discovery only, not an acceptance run.

For Windows, use [the acceptance wrapper](WINDOWS_ACCEPTANCE.md). A provisional run with unapproved locks is not frozen acceptance; review and explicitly approve exact Go lock hashes with `-NoBootstrap -ApproveGoLocks`. Tool and test stages are independent where prerequisites allow; a failed or blocked required stage prevents automated acceptance. Automated Windows success does not establish native smoke, other platforms, upstream completeness or agent evaluation.
