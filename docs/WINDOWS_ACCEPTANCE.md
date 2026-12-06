# Windows acceptance (PowerShell 7+)

This maintenance procedure requires the **full** distribution. The installed skill profile intentionally excludes the acceptance wrapper and its test suite; use the [distribution guide](DISTRIBUTIONS.md) to obtain the full archive.

Run only the bundled example in an extracted working copy (the source folder name may differ from `wails3-stable`); do not point this script at a production project. It is not a native GUI smoke test. The owner’s v1.2.4 Windows run passed all 27 automatic stages (exit 2 for unapproved locks), including the pinned runtime contract suite. See [owner evidence](WINDOWS_NATIVE_EVIDENCE_v1.2.4.md). The changed v1.3.0 requires a fresh run.

## Prerequisites and policy

From `versions.json`: Go 1.26.0 or newer (CI pins 1.26.11), Wails CLI exactly v3.1.0 (official module build information), stable Node 22 or newer (CI pins 22), TypeScript exactly 5.8.3, Python 3.10+ with compatible pinned packages, npm, Git, GCC compatible with Go's Windows race detector, WebView2, network access to package repositories and vulnerability databases. PowerShell 7+ (`pwsh`) is required; Windows PowerShell 5.1 is not supported. The runner targets Windows amd64. Newer stable versions are admitted to real checks, not declared compatible merely because of their version. Python 3.15, Go 1.27.4 and Node 26.14.0 are user-reported target versions; Go and Node independent checks passed on the actual Windows machine. Python 3.15.2 failed to build the optional PyYAML C extension in v1.2.2, and the pure-Python build passed in v1.2.3.

No global tools are updated. The runner uses an existing verified Wails CLI if possible; if absent or mismatched it installs v3.1.0 into `.acceptance-local/tools/wails` with an isolated GOBIN and rechecks its build information. TypeScript is installed from the checked-in tool lockfile using `npm ci` into `.acceptance-local/frontend-tools` and invoked directly via Node. The same selected `npm.cmd` is used for installation, native verification and audits. Python dependencies and pip-audit are installed into separate local virtual environments. `govulncheck` is installed in `.acceptance-local/tools`. Network failures and incompatible Python wheels/builds are recorded, not silently ignored. The PyYAML install subprocess receives `PYYAML_FORCE_LIBYAML=0` to avoid its optional C extension without changing the parent environment. For a Python dependency failure, review the error; optionally select an already installed supported interpreter with `-PythonExe` (do not automatically change or downgrade the system Python).

GCC is discovered from PATH or known MSYS2 UCRT64 roots (`MSYS2_ROOT`, `MSYS2_HOME`, `C:\msys64`). For a custom MSYS2 installation with GCC absent from PATH, pass `-GccBin` with its exact `ucrt64\bin` directory. The race stage checks `gcc -dumpmachine` for `x86_64-w64-mingw32` and verifies that `gcc --print-file-name=libsynchronization.a` names a real file; actual `go test -race` establishes compatibility. Only that stage enables CGO, while default Windows Wails checks use CGO_ENABLED=0. The parent shell environment and persisted Go settings are not changed. The runner does not install compilers or system dependencies. Do not bypass enterprise execution policy; use an approved local script execution method.

## Run

From the extracted skill root in PowerShell 7:

```powershell
.\scripts\acceptance.ps1
```

Optional explicit paths (examples, adjust to your installation):

```powershell
.\scripts\acceptance.ps1 -GccBin 'C:\msys64\ucrt64\bin'
.\scripts\acceptance.ps1 -PythonExe 'C:\Python312\python.exe'
```

The report is replaced on rerun. It records all discovered tools and each named stage's result, commands, exit codes, and dependency/artifact SHA256 hashes. Independent checks continue after failures; only stages with missing prerequisites are blocked. The runner deliberately separates Python validation, Node tests, TypeScript checks, pure Go tests, race detector, native Wails build, and the dependency scans. A missing GCC blocks race tests but not ordinary native builds. It removes the two previous example executables immediately before a new native build to avoid reporting stale binaries as newly built. No other user projects are touched.

The shipped Go lockfiles came from the owner's actual Windows bootstrap. They are candidate dependency files, not approval evidence. A plain run may build and test with them, but cannot exit 0 before explicit review. If locks are missing and bootstrap is enabled, the runner resolves dependencies. Review the graph and exact lock bytes, retain the files, then explicitly approve:

```powershell
.\scripts\acceptance.ps1 -NoBootstrap -ApproveGoLocks
```

`-NoBootstrap` blocks native verification when go.sum is missing or empty. `-ApproveGoLocks` records approval for exact SHA256 digests of the existing Go files in `.acceptance-local/go-lock-approval.json`; it cannot bootstrap and approve in the same run. Changed bytes invalidate approval, and a normal rerun cannot silently establish it. The runner snapshots Go and both frontend lockfiles and detects mutation. Exit codes:

| Code | Meaning |
|---|---|
| 0 | All required automated Windows stages passed and current Go lock hashes were explicitly approved. |
| 1 | At least one required stage failed, was blocked, or the runner could not complete. |
| 2 | All required automated Windows stages passed but the current Go locks remain unapproved. |

Stage statuses: PASS (completed), FAIL (nonzero command or violated contract), BLOCKED (missing prerequisite, unavailable tool or timeout), SKIPPED (manual/out-of-scope checks). Manual smoke, other platforms, upstream comparison and actual agent evaluation are explicitly skipped, not part of exit 0. Failure takes precedence over provisional status. The report lists Python executed/pass/fail/error/skip counts separately; a platform-dependent skipped case is not counted as passed. ANSI/OSC escapes are stripped. Timeout cleanup targets the current Windows process tree by PID, with a direct child fallback; it is best effort if a child has detached and requires real Windows timeout validation. No missing or failed scan is counted as a pass.

Send `acceptance-report.txt` even when it reports failure; inspect it for local paths, usernames, private repository information and unexpected secrets from third-party tools before sharing. If bootstrap succeeded, include reviewed `examples/desktop/go.mod` and `go.sum`. Do not send the local virtual environments, binaries or caches.

## Manual smoke

Only after the native build stage reports PASS, run `examples/desktop/bin/desktop.exe` and follow [native smoke](NATIVE_SMOKE.md). Record each scenario independently; do not infer native IPC from unit tests. Use the debug executable `desktop-debug.exe` for diagnostics if needed. A successful Windows run does not close Linux/macOS, upstream traceability, real agent evaluation, or unresolved advisory requirements. See [audit status](AUDIT_STATUS.md) and [security gate](SECURITY_GATE.md).
