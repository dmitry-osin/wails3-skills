# Integrated desktop example

A small source project: Go services, typed progress, two windows via menu, optional tray, bounded cancellable work, bundled browser ES modules, and isolated HTTP handler with tests. The HTTP handler is deliberately not mounted by default; see [HTTP guidance](../../references/assets-http.md). The example is not a packaged installer. All comments in code are English.

## Run the checks

From the skill root, install `requirements-dev.txt` with Python 3.10+, Go 1.26+ (CI 1.26.11), stable Node 22+, TypeScript CLI 5.8.3 (`npm install -g typescript@5.8.3`), the Wails CLI (`go install github.com/wailsapp/wails/v3/cmd/wails3@v3.1.0`) and the OS prerequisites. Put the CLI on PATH. The bundled runtime does not need an npm dependency. The dependency-free frontend package lock is included. The supplied `go.mod` and `go.sum` are the exact locks from the successful Windows dependency bootstrap on v1.2.2. Review them; they are not automatically approved. Run `python scripts/verify_examples.py --bootstrap` only for intentional dependency resolution. Review and commit the resulting go.mod/go.sum; strict `--native` refuses missing or changed locks. `python scripts/verify_examples.py --native` runs local checks, then frozen dependency checks, generation, typecheck, vet and tests for both default and production tags, and debug/production builds. No generated bindings are fabricated or committed. The example uses the pinned CLI's bundled runtime and `-b` generation. `frontend/dist` is generated from `frontend/src` by the verification script; it is not shipped in either archive. Do not launch until generation succeeds. The native typecheck uses actual generated JS bindings and declaration files emitted from the pinned bundled debug runtime source map. The original `/wails/runtime.js` import is preserved for execution. The source-map extraction is an example-specific, pinned-version solution; for npm-based projects use official package declarations. See [bindings](../../references/bindings.md).

On Windows run `examples/desktop/bin/desktop.exe`; on Linux run `examples/desktop/bin/desktop` in a graphical session. For macOS use the native app bundle from an equivalent pinned CLI scaffold for distribution; direct executable smoke is not installer verification. Try Greet, Run job, Cancel, open preview, close preview, Quit; the tray is enabled by default on Windows and opt-in elsewhere. Set `WAILS_EXAMPLE_TRAY=0` to disable or `WAILS_EXAMPLE_TRAY=1` to enable. Environment overrides must be inherited by the launched process. Test event filtering between two windows. Verify cancellation actually reaches Go and the job stops, not just the UI. On Linux/macOS, launch from a terminal for debugging. See [acceptance criteria](../../docs/ACCEPTANCE_CRITERIA.md).

Local checks require stable Node 22 or newer and TypeScript 5.8.3; they can run on Go 1.23 in GOPATH mode for pure Go packages only: `python scripts/verify_examples.py`. This does not compile Wails. Never mark an unexecuted native test as passing.

Use the **Demo** application submenu for clipboard actions, opt-in global shortcut enable/disable, preview, and Quit. Drop files onto the marked target; only the number of files is shown. Follow [native smoke cases](../../docs/NATIVE_SMOKE.md). The owner confirmed these native features on v1.2.4 Windows, except tray menu actions and exhaustive negative cases; repeat the revised build.

For Windows, the full distribution’s acceptance runner installs TypeScript locally, scopes CGO to race checks, and invokes strict `--native-only` separately from local tests. For a single Windows command and report, see [Windows acceptance](../../docs/WINDOWS_ACCEPTANCE.md). The debug artifact is `bin/desktop-debug.exe` on Windows (`bin/desktop-debug` elsewhere); only the production artifact is intended for release review.


In v1.2.4 `Work` returns a partial completed count with nil error for expected context cancellation, not for deadlines or genuine failures. The controller queues early Cancel until valid progress acknowledges backend registration, and uses the actual runtime `CancelError` for UI classification. The native verification pipeline includes a real upstream runtime contract suite against a controlled transport before compilation; no generated runtime/bindings are edited. The desktop middleware responds only to the optional custom.js HEAD probe (204); GET and IPC remain unchanged. The favicon is embedded normally. Follow the updated smoke protocol in both builds. See [cancellation details](../../references/concurrency.md).

## Windows tray and light theme (v1.3.0)

The default Windows build shows a tray icon even when opened from Explorer (unless its inherited environment explicitly disables it). Check the hidden notification icons, then Show and Quit. On Linux/macOS the tray remains opt-in because native desktop availability differs. To override the default temporarily, from the skill root use:

```powershell
$env:WAILS_EXAMPLE_TRAY = "0"
Start-Process .\examples\desktop\bin\desktop.exe -Wait
Remove-Item Env:WAILS_EXAMPLE_TRAY
```

A PowerShell-local variable does not propagate to an already-running Explorer. Use Start-Process from the same shell for overrides. For a fresh build, run `python scripts/verify_examples.py --native` from the skill root, or the acceptance wrapper from the full distribution. The demo uses explicit white backgrounds, black text and `color-scheme: light`, including controls; verify the main and preview windows under both system themes. The global shortcut is Ctrl+Shift+F9 on Windows/Linux and Cmd+Shift+F9 on macOS; actual activation and OS/compositor approval must still be verified. No console is expected for ordinary Windows GUI builds. See [v1.2.4 evidence](../../docs/WINDOWS_NATIVE_EVIDENCE_v1.2.4.md).
