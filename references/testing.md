# Verification matrix and handoff

Record each check as PASS, FAIL, BLOCKED or NOT RUN, with command, scope and reason. Source inspection is not execution evidence. Avoid claims of complete cross-platform support without real tests.

| Layer | Minimum evidence |
|---|---|
| Pure Go | gofmt, `go vet`, `go test`; table-driven validation and failure tests |
| Concurrency | race checks on supported targets, cancel/stop behavior, no leaks or deadlocks |
| Contract | regenerate bindings, frontend type check, JSON/error/cancellation scenarios |
| Frontend | existing lint/test/build scripts, loading/error/empty states, listener disposal |
| Native | real app launch, binding roundtrip, dialogs, relevant events/windows, normal shutdown |
| Distribution | production build and target installer/package, fresh install, upgrade/uninstall if relevant |
| Security | input validation tests, advisory scan, production configuration review |

Run `go vet ./...` and `go test ./...` with project-supported tags after generating necessary assets. Use `go test -race ./...` when supported; if Wails dependencies block headless checks, run pure domain/service packages separately and record the missing native tests. Do not create fake build tags just to conceal compilation failures. Run frontend commands from its actual directory, using the existing package manager. Generate bindings before checking types. Verify the frontend output and run `wails3 build` with real platform prerequisites.

For service tests cover valid and invalid input, failing storage, cancellation, concurrent calls, empty results and no side effects on failure. Fake native capabilities via small interfaces. For native smoke tests include startup/quit, one real IPC call, dialog cancel/selection, event subscribe/unsubscribe, and any feature changed. Test platform-specific behavior only where supported. Browser/server-mode tests can complement but never replace native checks. For cancellation, include a real pinned CancellablePromise/Call test with a controlled transport, and a native IPC test that verifies absence of unexpected unhandled rejections and actual backend resource cleanup. A mocked ordinary Promise alone cannot prove this contract. Use clean test profiles and avoid touching real user data.

Handoff template:

```text
Effective Wails / CLI / runtime versions:
Target OS / architecture / build tags:
Changed files and rationale:
Commands executed and results:
Native checks executed:
Blocked / not run (reason, next action):
Security findings and residual risks:
```
