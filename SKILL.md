---
name: wails3-stable
description: Develop, migrate, review, debug, test and package Go desktop applications using stable Wails v3, native WebViews, Go services, generated TypeScript or JavaScript bindings, events, windows, menus, system tray, dialogs, embedded assets and Taskfiles. Use for Wails v3 applications and explicit migrations from Wails v2 or v3 prereleases; not for unrelated Go backends or v2-only maintenance.
license: MIT
compatibility: Wails v3.1.0 baseline; Go 1.26 or newer; platform WebView dependencies; frontend toolchain as required by the project.
metadata:
  author: Dmitry Osin
  version: "1.3.1"
  wails-baseline: "v3.1.0"
  reviewed-date: "2026-12-06"
---

# Wails 3 Stable

Use this skill to build maintainable desktop applications for Windows, macOS and Linux. Preserve the existing project's frontend framework, architecture, toolchain and conventions unless a change is justified. Write code comments in English. Prefer simple functions, early returns, explicit error handling, small interfaces and low cyclomatic and cognitive complexity. Do not prescribe an architectural framework for a trivial application.

## 1. Inspect before changing

Read `go.mod`, `go.work` if present, applicable `replace` directives, entry points, `Taskfile.yml`, platform build tasks, frontend manifest and lockfile, generated binding imports, tests and CI. Check the effective module, not merely a dependency declaration. Identify target OS/architecture, frontend framework, selected build tags and existing working tree changes. Do not overwrite unrelated work.

```sh
go version
go env GOMOD GOWORK GOOS GOARCH CGO_ENABLED
go list -m -json github.com/wailsapp/wails/v3
wails3 version
wails3 doctor
```

If the project uses v2, use the migration reference only for an explicitly requested port. If it uses a prerelease, report that and propose a separate upgrade. Do not mix major-version APIs or silently bump dependencies. For a new project use the stable baseline recorded in `versions.json` (v3.1.0 for this edition); if a newer stable release is desired, establish it from official tags and release notes first. Stable does not mean every feature is stable.

## 2. Establish the toolchain

For a new project, install the matching CLI and choose a template supported by its `init --help`. Example:

```sh
go install github.com/wailsapp/wails/v3/cmd/wails3@v3.1.0
wails3 doctor
wails3 init -n myapp -t vanilla
```

Confirm the template name with the pinned CLI; the documented bare `vanilla` template uses TypeScript. Inspect the generated files, set the real Go module path and use the exact Wails dependency and matching `@wailsio/runtime` version where the npm runtime is used. Do not introduce the npm runtime into a template using another supported runtime delivery mechanism without a reason. Prefer the latest security-patched Go toolchain compatible with the project's requirements; the baseline module declares Go 1.26.0 and CI uses Go 1.26.11. Use project lockfiles and reproducible commands. See [toolchain and build](references/building.md).

## 3. Design the boundary

Keep domain logic and storage independent of Wails. Treat each registered service as a narrow frontend-facing adapter, not an unrestricted operating-system API. Wire dependencies explicitly in `main` or a composition root. A single app owns its windows and services; mutable services are shared and may receive concurrent calls. Keep UI state in the frontend and authoritative business state in Go. Prefer constructor injection, small capability interfaces, explicit DTOs and test doubles for native operations. Add packages only when their boundaries have a purpose.

```go
app := application.New(application.Options{
    Name: "My App",
    Assets: application.AssetOptions{
        Handler: application.AssetFileServerFS(assets),
    },
    Services: []application.Service{
        application.NewService(&GreetService{}),
    },
})
app.Window.NewWithOptions(application.WebviewWindowOptions{
    Name: "main",
    Title: "My App",
    URL: "/",
})
if err := app.Run(); err != nil {
    log.Fatal(err)
}
```

This is an excerpt; see [application and services](references/application.md) for a complete minimal Go entry point. Register services before `Run`. Run the app from the main entry goroutine. Use Wails' manager APIs, not legacy flat alpha calls or the v2 runtime context pattern.

## 4. Services and frontend contracts

- Use `application.NewService` for pointers to concrete named service types; audit all exported methods including promoted methods for unintended exposure.
- Return explicit data and errors. Validate in Go even when the frontend validates. Never expose raw secrets, privileged shell calls, arbitrary filesystem access or unfiltered internal errors.
- Use explicit JSON tags and test nil/empty collections, optional fields, numerical precision and error cases.
- Use a first `context.Context` parameter for cancellable bound work when supported by the pinned generator. Pass cancellation and timeouts into IO; never store the context as a global v2-style runtime handle. For Wails v3.1.0, define a distinct normal cancellation outcome for cooperative jobs; a late returned Go `context.Canceled` error can produce an unhandled `CancelledRejectionError` even when the original await is caught. Preserve real errors and deadlines, test the actual runtime, and do not globally suppress rejections. See [cancellation details](references/concurrency.md).
- Implement `ServiceStartup(context.Context, application.ServiceOptions) error` and `ServiceShutdown() error` only when needed. Roll back failed startup acquisitions inside ServiceStartup; do not rely on ServiceShutdown for failed initialization. Keep shared dependencies alive until consumers stop. Manage background work with cancellation and bounded shutdown. Synchronize shared state; do not hold locks across UI callbacks or blocking IO.
- Regenerate bindings using the actual project command or `wails3 generate bindings`; read `--help` and Taskfile flags. Never edit generated output. Import actual emitted paths rather than inventing names. Await calls, handle promise rejection and render loading, error and empty states.

See [bindings and frontend](references/bindings.md).

## 5. Native UI and events

Use `app.Window`, `app.Event`, `app.Dialog`, `app.Menu`, `app.SystemTray` and other managers only when their public API exists in the pinned version. Give windows meaningful unique names. Define ownership, close/hide/quit behavior and subscription cleanup. Use request/response methods for commands and typed events for notifications or progress. Register event payloads once with `application.RegisterEvent[T]("name")` in `init`; use matching types and names. Do not rely on prerelease tutorials for signatures. Treat dialog cancellation as a no-op, not an error. Set explicit foreground/background colors or a complete theme; test light and dark OS settings and form controls. Verify tray availability and process environment inheritance, and distinguish shortcut registration from actual delivery. Verify native behavior on each supported OS. See [native UI](references/native-ui.md).

## 6. Security and reliability

Treat renderer code, events, file paths, URLs and IPC payloads as untrusted. Keep privileged operations in narrow Go services with validation and explicit authorization where applicable. Use local trusted frontend assets; open external links outside the privileged WebView after validating schemes. Review content security policy, origin/navigation constraints and advisory status for the exact release. Do not load arbitrary remote documents or iframes into a privileged window. Do not ship dev servers, debug MCP endpoints, inspectors or signing secrets in production. Review [security](references/security.md) before adding native or network capabilities.

## 7. Build and verify

Use generated or existing Taskfiles as the source of truth. Build fresh assets before embedding; use the project-specific bindings generation and frontend build steps. Prefer `wails3 dev` during development, `wails3 build` for production builds and `wails3 package` for packaging if the relevant tasks exist. Do not apply GTK3 instructions from older releases to v3.1.0. Wake, experimental purego backends and mobile targets are opt-in only. Do not claim server mode proves native integration.

For every change, execute feasible checks: formatting, `go vet`, `go test`, race tests for concurrent packages on supported toolchains, frontend type checking/lint/tests, fresh binding generation, production build and relevant native smoke tests. Run `govulncheck` and dependency audits when available, distinguishing missing tools from successful checks. See [verification](references/testing.md).

## 8. Handoff and maintenance

Summarize changes, decisions, effective versions, generated artifacts, commands actually executed, their results and untested behavior. Do not declare a build or platform supported from source inspection alone. If the environment lacks the toolchain, give exact next commands and mark the checks blocked. If upgrading Wails, verify all APIs used against the target module source or versioned API reference; read the release notes, regenerate bindings, compare template changes and repeat the native build matrix. See [migration](references/migration.md) and [sources](references/sources.md).

## 9. Route detailed work to the relevant reference

Read only the references needed for the task. Use [lifecycle](references/lifecycle.md), [concurrency](references/concurrency.md), [events](references/events.md), [windows](references/windows.md), [menus and tray](references/menus-tray.md), [desktop integration](references/desktop-integration.md), [assets and HTTP](references/assets-http.md), [performance](references/performance.md), [packaging and updates](references/packaging.md), [debugging and MCP](references/debugging-mcp.md), and the platform notes for [Windows](references/platforms/windows.md), [Linux](references/platforms/linux.md), [macOS](references/platforms/macos.md). For exact versions, run `python <skill-root>/scripts/verify_versions.py --project <project> --frontend frontend` (read-only; inspect environment first). For bundled runtime use `--bundled` only after verifying the asset handler and imports. Version checks are not compatibility tests. Do not equate generated bindings with an authorization boundary; `//wails:ignore` is not access control. Use [desktop example](examples/desktop/README.md) as a starting point, not proof of native support. Read [acceptance criteria](docs/ACCEPTANCE_CRITERIA.md) and [audit status](docs/AUDIT_STATUS.md) before asserting release readiness. Never run network installs, native automation or modify a project without task authorization.

For the bundled example, dependency resolution (`--bootstrap`) and strict native verification (`--native` / `--verify`) are separate. Missing or changing Go locks fail the latter. Inspect [known upstream issues](docs/KNOWN_ISSUES.md) and [security gate](docs/SECURITY_GATE.md) before distribution. A successful dependency scanner does not clear native IPC or unresolved upstream advisory risks.

The installed agent distribution retains the references, example, version inspector and example verification tools. Resolve script and example paths relative to this SKILL.md, not the application repository root. Full repository maintenance tests, release packaging, upstream inventory and Windows acceptance wrapper belong to the full distribution; see [distribution profiles](docs/DISTRIBUTIONS.md). Do not run example setup or validation in the application directory.
