# Native smoke protocol

Record OS/version, architecture, WebView version, Wails module and CLI build info, Go version, commit, go.mod/go.sum hashes, executable hash, commands, logs and each result as PASS/FAIL/BLOCKED. Run in an interactive graphical session on Windows, Linux (test X11/Wayland as appropriate), and macOS. Run only on a test account or with consent for clipboard and global shortcuts. Do not record clipboard content or file paths.

| ID | Scenario | Expected |
|---|---|---|
| N01 | Start application with pinned generated bindings | UI loads, no missing modules, no debug/MCP endpoints in release |
| N02 | Valid and invalid Greet; overlap with Work | Correct errors/results; independent UI state |
| N03 | Run Work, cancel during progress, rerun | Go context cancels and slot is freed; no 422/context canceled or unhandled CancelledRejectionError; inspect backend evidence, not UI only |
| N04 | Open preview; start jobs in both windows | Menu visible, separate progress by job ID, no cross-window state overwrite |
| N05 | Close preview while work active; reopen | Job stops or bounded fallback frees slot; no stale results or subscriptions |
| N06 | Copy demo text, inspect clipboard length | Only on explicit action; success/denial correct; no sensitive payload logging |
| N07 | Drop one/multiple harmless test files; drop outside target | Count only; no file opened, paths not exposed; outside target ignored |
| N08 | Enable global shortcut, test while unfocused, disable | OS approval honored; duplicate/conflict errors handled; after disable no action |
| N09 | Tray (default on Windows; opt-in elsewhere), Show, Quit | Icon appears, Show makes window visible, Quit exits and removes icon |
| N10 | Repeated Quit with active jobs, then restart | No zombie/hang; context/resources released; record issue #6645 if reproduced |
| N11 | Malformed IPC and untrusted navigation in isolated fixture | Invalid input and unsafe origins denied; no privileged action |
| N12 | Install/upgrade/uninstall packaged product where relevant | Launch and data migration/rollback work; compilation alone is insufficient |

For cancellation use instrumentation in a test build or debugger to confirm `context.Canceled`, the partial-count/nil-error outcome, and active-map cleanup. In Debug and Production repeat Cancel before first progress, during progress, just before finish, double-click Cancel, rerun, close an active window, and run independent jobs in two windows. Confirm no unhandled cancellation rejection, no optional script/favicon 404, normal completion still displays Finished, and invalid input still displays a genuine error. A queued early cancel waits for valid progress; if the job finishes first, completion is valid. For the optional script, HEAD should be 204 with no JS type; GET remains the intentional 404 if requested manually. No blanket console/network error suppression is allowed. Do not add a privileged diagnostic method to production IPC. Mark manual tests BLOCKED if desktop permissions or OS behavior prevent completion. Record the actual platform and do not infer other platforms from one passing result.

For v1.3.0 also verify main and preview UI under light and dark OS themes: white background, black text, readable input, enabled/disabled controls and focus. Launch the Windows EXE from Explorer with no tray override, then test `WAILS_EXAMPLE_TRAY=0` from the same PowerShell session using Start-Process. Check actual tray menu actions, repeated exit, and updated shortcut notification. Historical v1.2.4 owner evidence: [Windows acceptance](WINDOWS_NATIVE_EVIDENCE_v1.2.4.md).
