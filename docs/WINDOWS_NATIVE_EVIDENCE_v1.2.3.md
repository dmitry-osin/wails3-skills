# Windows v1.2.3 evidence (historical)

Owner report dated 2026-12-06T00:15:30Z (SHA256 `6bd389667d8a7751fcd231e41e97e8a456b2869a6589b24fa6a533bb67487c9e`). Windows 11 Pro 26H2 build 26300, amd64; Go 1.27.4, Wails CLI/module v3.1.0, Node 26.14.0, npm 12.2.3, Python 3.15.2, GCC UCRT64 16.2.0, TypeScript 5.8.3, WebView2 158.0.4370.61.

All 27 automated stages passed, exit 2 (locks not explicitly approved). Python 114 passed, 1 skipped (symlink unavailable); Node 9 passed; independent Go tests and race/vet passed at package level. PyYAML 6.0.3 pure-Python wheel built successfully, npm version consistent, TypeScript installed from lockfile. Both debug/production binding generation, typecheck, Go vet/test/build succeeded. Five scans reported no known vulnerabilities in scope. Go and frontend lock hashes unchanged. The report lists these generated artifact hashes:

| Executable | SHA256 |
|---|---|
| `desktop-debug.exe` | `4461652e13dceac74529dda6e96da0ba243bbc2304e06452aa73c7f5e910787d` |
| `desktop.exe` | `bb653819c6d142d99abf606d1e3d63baa13fa7b79c14a39b74934da0dc2d3a56` |

The owner subsequently confirmed Debug GUI startup, Greet, normal Work, Cancel stopping progress, another Work after Cancel, no hang and normal exit. DevTools showed optional custom.js/favicon 404, POST /wails/runtime 422 and a late CancelledRejectionError caused by `RuntimeError: context canceled` after Cancel. No backend cleanup instrumentation or Production GUI smoke was supplied. This is evidence for the earlier revision, not acceptance of v1.2.4. Other native features and platforms, full upstream comparison and agent evaluation are still not verified.
