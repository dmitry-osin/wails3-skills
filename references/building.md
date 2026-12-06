# Toolchain, builds and packaging

Baseline v3.1.0, Go >=1.26.0. Prefer a security-patched toolchain (CI pins Go 1.26.11). Install an exact CLI version. `wails3 doctor` diagnoses environment dependencies. Inspect `wails3 --help`, subcommand help and existing Taskfiles; do not assume flags from v2 or a nightly.

| Target | Default requirements |
|---|---|
| Windows | WebView2 Runtime, Go and the project's frontend tooling; installer tooling for chosen package |
| macOS | Xcode command line tools, native SDK, Go, frontend tooling |
| Linux | C compiler, pkg-config, GTK4 and WebKitGTK 6.0 development/runtime libraries, Go, frontend tooling |

Example Debian/Ubuntu packages on distributions providing the current stack: `build-essential pkg-config libgtk-4-dev libwebkitgtk-6.0-dev`. Check distribution versions first. GTK3/WebKitGTK 4.1 is a legacy v3.0.x path, not a v3.1 baseline. Do not downgrade dependencies or switch branches without explicit rationale. Experimental CGO-free macOS/Linux backends and Wake were introduced in 3.1; do not enable them in ordinary production builds without approval and native verification. Windows supports a CGO-free Wails build in typical configurations; other project dependencies can change that requirement.

## Commands

```sh
wails3 doctor
wails3 dev
wails3 generate bindings
wails3 build
wails3 package
```

These are entry points, not a mandatory sequential script: `dev` is long-running, and the project's tasks may already generate bindings and build frontend. Respect its build tags, npm/pnpm/yarn commands, output directories, environment, signing configuration and platform task dependencies. For fresh installs use the package manager's locked install. For production verify that the generated frontend `index.html` and other assets are embedded (`//go:embed all:frontend/dist` in common templates). `AssetFileServerFS` or the supported bundled asset handler must match the pinned template. Avoid accidental devserver use in release builds. Never hand-edit generated files to fix a build.

## Packaging and CI

Use native Windows, macOS and Linux jobs for release targets. Cross-compilation is conditional on the target platform and chosen dependencies; do not promise it by setting GOOS alone. NSIS/MSIX on Windows, application bundles and signing/notarization on macOS, AppImage/deb/rpm on Linux are platform- and Taskfile-dependent. Verify availability before naming an artifact. Pin toolchains and lockfiles, keep signing secrets out of logs, sign only authorized artifacts, record checksums and test install/uninstall/upgrade. Check that release binary has the expected architecture and no development-only capabilities.

## Server and development tooling

Server mode is optional: inspect the pinned `server` build tag and actual task configuration before using it. It is not a native desktop test and introduces a network trust boundary. Do not expose it publicly by default. Wails MCP is development-only; check the target version's configuration before enabling and keep it out of release artifacts. Mobile, experimental purego and Wake require explicit opt-in and separate validation.

## Troubleshooting

| Symptom | First checks |
|---|---|
| Missing import/method | effective module, replacements, CLI version, source at that tag |
| Blank window | frontend build output, embed root, index.html, browser console in dev, route/base path |
| Binding missing | service registered before Run, generator flags/build tags, exported method, stale frontend |
| Linux compiler error | GTK4/WebKitGTK 6.0 pkg-config, CGO, distro/toolchain |
| Windows startup failure | WebView2 installation, architecture, logs, packaged resources |
| Development works, release fails | fresh assets, production flags, environment, installer dependencies |

Sources: [installation](https://wails.io/getting-started/installation/), [Linux packaging](https://wails.io/guides/build/linux/), [v3.1 announcement](https://wails.io/blog/wails-v3-1-released/), [pinned go.mod](https://github.com/wailsapp/wails/blob/v3.1.0/v3/go.mod).

## Manual build and tags

A minimal example can run `wails3 generate bindings -ts`, build frontend assets, then `go build -tags production -o <output> .`; match binding-generation build flags to the actual compiled service set (inspect `wails3 generate bindings --help` for the pinned flag). On Windows add `-ldflags=-H=windowsgui` for a release executable, not for troubleshooting. A server build with `-tags server,production` is a distinct product. Do not combine server or mcp tags into a native release. A non-CGO fallback main must fail explicitly and must never be reported as a native build. Check `go env CGO_ENABLED GOOS GOARCH`, `pkg-config --modversion gtk4 webkitgtk-6.0` and `go list -tags production -json .` to see selected files. See [desktop example](../examples/desktop/README.md).

## Frozen example verification

`python scripts/verify_examples.py --bootstrap` explicitly resolves Go dependencies in the bundled example. Review and commit `go.mod` and `go.sum` before the separate `--native` (or `--verify`) mode. Native verification refuses missing locks, checks `go mod tidy -diff` and `go mod verify`, uses `GOFLAGS=-mod=readonly`, and compares the lock bytes after the attempt. For both default and production tags it regenerates bindings, typechecks real frontend imports, runs vet and tests. The production executable is built last. No `mcp` or `devtools` tags are added. Upgrade dependency versions only as a separate reviewed change followed by bootstrap and full verification.

The example uses Windows native `CGO_ENABLED=0` and Linux/macOS `CGO_ENABLED=1`; match security scans to the actual build profile. Enable CGO independently for race tests, using a compatible MinGW-w64 compiler on Windows. The source package includes real Windows-resolved Go locks as candidates; the local Windows acceptance runner requires explicit approval of their SHA256 hashes with `-NoBootstrap -ApproveGoLocks`, persists only local approval state, and reverts to provisional after changes.
