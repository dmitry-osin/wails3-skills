# Known upstream issues

Reviewed 2026-12-05 for v3.1.0. These are upstream reports, not locally reproduced failures. Recheck status and release notes before selecting a newer stable baseline. Do not prescribe speculative fixes or disable OS security protections.

| Issue | Affected platform/version | Reported risk | Required release check | Confirmed fix |
|---|---|---|---|---|
| [#6645](https://github.com/wailsapp/wails/issues/6645), 2026-12-03; follow-up to #6375 | Windows, Wails v3.1.0 | Quit teardown failure/hung process | Test repeated shutdown with active work, windows and tray; collect exit status and diagnostics; block release on failure | Not established here |
| [#6640](https://github.com/wailsapp/wails/issues/6640), 2026-12-01 | Windows Smart App Control; unsigned CLI | CLI execution blocked by code integrity | Verify approved signed/trusted tooling under actual enterprise policy; preserve Smart App Control | Not established here |
| [GHSA-2p5f-2gx8-mh8m](https://github.com/wailsapp/wails/security/advisories/GHSA-2p5f-2gx8-mh8m) | Wails v3, exact affected range unresolved | Residual cross-origin frame/IPC concern | No untrusted child frames; perform origin and IPC-negative tests and review advisory before release | Partial mitigation noted in v3.0.0; full fix unknown |

See [security advisory register](SECURITY_ADVISORIES.md), [native smoke](NATIVE_SMOKE.md) and [platform guidance](../references/platforms/windows.md). Prefer confirmed upstream fixes over local patch speculation. For shutdown issues, retain bounded job lifetime and deterministic cleanup; do not terminate a process with outstanding persistent writes as a routine shutdown strategy.


## Observed in the example on Windows (v1.2.3)

Cancel stopped progress and allowed another job, but the original IPC request returned 422 and Wails raised `CancelledRejectionError` after the promise had already cancelled. The v1.2.4 change addresses the example's expected-cancellation result contract and the early registration race; it does not claim a framework patch or suppress genuine errors. See [concurrency](../references/concurrency.md). Owner v1.2.4 Debug passed all 12 runtime-fix smoke scenarios; Production launch/workability was reported, not all cancellation variants. Repeat for v1.3.0.

## Observed in the example on Windows (v1.2.4)

Tray icon appeared in both CGO=0 and CGO=1 GUI builds when started from the PowerShell session containing the opt-in environment variable. Explorer did not inherit that shell-local variable. No framework registration defect was established. v1.3.0 enables the Windows demo tray by default; other platforms remain opt-in. A WebView2 teardown log reported Windows error 1412; no causal link to the tray or persistent process was established. Repeat shutdown and confirm process exit and icon removal. See [owner evidence](WINDOWS_NATIVE_EVIDENCE_v1.2.4.md).
