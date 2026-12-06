# Windows artifact evidence (v1.2.2 run)

Owner-supplied Windows acceptance report dated 2026-12-05 23:50 UTC and artifact archive were inspected. Go 1.27.4, Wails CLI v3.1.0, Node 26.14.0, GCC UCRT64 16.2.0, Python 3.15.2. 21 stages PASS, 2 FAIL, 2 BLOCKED, exit 1. Actual independent Go tests, race detector, Go vet, nine Node tests, TypeScript local checks and installation, Wails doctor, bootstrap, debug bindings generation, both Go scans, Python and frontend audit passed. Both EXE hashes were MISSING. PyYAML optional extension compilation failed, then Python validation/regressions were blocked. Native frontend typecheck failed with four TS2339 diagnostics before native compilation. Production bindings and GUI smoke were not reached. The prior npm wrapper selected a different npm version from the interactive shell.

## Candidate Go locks

Copied byte-for-byte from the owner-supplied archive, independently compared against the report:

| File | SHA256 |
|---|---|
| `examples/desktop/go.mod` | `0b6a735bc985c268a6e1a5d0daa82b48ad979f5e3e68c2ee4abb4607c54dabab` |
| `examples/desktop/go.sum` | `8db3d7c6bb03f449ea27eb139be2a55912e2e409a50922274171436fdf914555` |

The Wails module and CLI share the v3.1.0 module checksum. `go mod tidy -diff` and `go mod verify` passed in the owner's report. No `replace` exists in the supplied module file. These checks are not a security guarantee or explicit dependency approval. Repeat strict checks and approve the locks explicitly before accepting. Local approval state is not distributed.

## Actual generated frontend

The supplied runtime-check contained runtime.js and runtime-debug.js. The latter embeds source maps with 28 original runtime TypeScript modules and one compiled JS entry. The supplied bindings export `Greet`, `Work`, `Progress`, `DemoNative`, `DemoProgress`, generated event creation and event-type augmentation. No generated binding was altered. The original application reproduced all four TS2339 errors with TypeScript 5.8.3. The revised declaration extraction, strict paths and generated event-index import pass typecheck using those same bindings. A separate intentionally invalid test rejected `Greet(3)` (TS2345) and assigning `event.data.completed` to string (TS2322). The temporary invalid test was removed; it is not production code.

The original runtime and bindings are not shipped; native checks regenerate them from the pinned CLI. Local network access and suitable Go/Wails were unavailable; the re-run of Windows acceptance, actual compile, production typecheck, IPC, other platforms, CI and security gate remain pending.

The later v1.2.3 Windows run passed both builds; see [historical Windows evidence](WINDOWS_NATIVE_EVIDENCE_v1.2.3.md). v1.2.4 reused these original runtime source modules and debug bindings for local runtime contract tests and strict type checking, not as evidence of a new native build.

The later [v1.2.4 Windows acceptance](WINDOWS_NATIVE_EVIDENCE_v1.2.4.md) confirmed both native builds and Debug cancellation smoke. v1.3.0 reuses the same original artifacts for local type/runtime checks; fresh native evidence for the changed release is pending.
