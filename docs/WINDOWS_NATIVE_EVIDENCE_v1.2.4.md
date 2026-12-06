# Owner-provided Windows evidence — v1.2.4

Observed on 2026-12-06. This is a redacted evidence summary, not an independent run in the authoring environment. The original owner report is not distributed because it includes local paths and machine details.

## Automated acceptance

Report start: 2026-12-06T00:56:56.028674+00:00. Skill 1.2.4; Wails v3.1.0; Windows 11 Pro 26H2 build 26300, amd64. Go 1.27.4, Python 3.15.2, PyYAML 6.0.3, Node 26.14.0, npm 12.2.3, TypeScript 5.8.3, GCC 16.2.0 UCRT64, Git 2.56.1, WebView2 158.0.4370.61.

- 27/27 automatic stages PASS, FINAL EXIT: 2 (Go locks not explicitly approved).
- Python: 117 passed, 1 skipped (symlink unavailable), 0 failed out of 118. Node: 14/14. Independent Go tests, race detector and vet passed.
- Real upstream runtime contract suite ran with strict unhandled-rejection policy before native compilation. Strict TypeScript, generator, vet, tests and build passed for both default and production tags. The report records group exit status, not individual runtime or Go test counts.
- All five dependency scan stages passed without reported findings (Go default/production, Python, npm frontend, TypeScript tooling); not a full native security assessment.
- Native builds use CGO_ENABLED=0, Windows GUI subsystem; race checks enable CGO separately.

| Artifact | SHA256 from owner report |
|---|---|
| go.mod | 0b6a735bc985c268a6e1a5d0daa82b48ad979f5e3e68c2ee4abb4607c54dabab |
| go.sum | 8db3d7c6bb03f449ea27eb139be2a55912e2e409a50922274171436fdf914555 |
| frontend/package-lock.json | 73034257af934c929d9ad953c1ed6701c3674f8c7c4d9658ff70630bdae9b7a4 |
| bin/desktop-debug.exe | e28ed2594868586bd2b03484cdae40e4494d3067ab06278b2d125285ae89edf3 |
| bin/desktop.exe | 61c7c42aaa9fdb5a132efdbe73be512c887ce96bf9367ab2bab9b2b666d1b1f5 |

Report SHA256: `b0ee72077759a5feb898b6881d609641aff8a966481a208221e7e5de186f8ecc`.

## Owner-reported manual checks

All 12 Debug runtime-fix scenarios passed: no favicon/custom.js 404, Greet, normal Work, Cancel immediately/during progress/near completion, repeated Cancel, rerun, no HTTP 422 or CancelledRejectionError on expected cancellation, and close during Work. These are GUI observations, not backend instrumentation or a proof of all timing interleavings.

Native integration: global shortcut in focused and unfocused windows, unregister shortcut, clipboard copy and length, file drop, preview window, app menu and Production launch/workability all reported PASS. Production was not separately confirmed against all 12 Debug scenarios.

Tray: initially not visible when launched by Explorer. Diagnostic console build with CGO=1 displayed icon. Both GUI-subsystem builds (CGO=0 and CGO=1) displayed icon when launched from the same PowerShell session with `WAILS_EXAMPLE_TRAY=1` via Start-Process. The evidence supports missing inherited environment as the explanation; it does not prove a Wails tray bug. Tray menu Show/Quit and repeated exit cleanup were not explicitly confirmed.

Diagnostic shutdown logged `Failed to unregister class Chrome_WidgetWin_0. Error = 1412`. No hang was reported in prior smoke; process exit and resource cleanup under repeated tray-enabled shutdown still require confirmation. Do not treat this message as a confirmed Wails root cause.

## Release scope

v1.3.0 preserves the pinned Wails version and locks, changes the demo palette, Windows tray default and shortcut notification, and updates instructions. Previous evidence is historical and does not attest to the changed release binary. Repeat the Windows runner and targeted smoke for v1.3.0. Go lock approval, Linux/macOS, full upstream comparison, native negative security checks, packaged installer validation, and real-agent evaluations remain open.
