# Migration to stable Wails 3

## Wails 2 to Wails 3

Inventory behavior and build a regression baseline before changing dependencies. This is a major-version port, not a search-and-replace. Preserve data formats, app identity, package metadata and frontend behavior. Keep the old build recoverable.

| Old v2 pattern | Stable v3 approach |
|---|---|
| `github.com/wailsapp/wails/v2` | `github.com/wailsapp/wails/v3` |
| `wails.Run` with `options.App` | `application.New`, window creation, `app.Run` |
| `Bind` | `application.NewService` registration |
| `OnStartup` / stored runtime context | explicit managers and optional service lifecycle hooks |
| `runtime.EventsEmit(ctx, ...)` | `app.Event.Emit(...)` |
| v2 context-based dialogs/window APIs | `app.Dialog` / specific window methods |
| `wailsjs` generated imports | actual v3 generated bindings and supported runtime |
| `wails.json`, `wails` CLI | template-based Taskfiles, build config, `wails3` |

Use the official migration guide and exact target version API for each change. Regenerate bindings, adapt async handling and window behavior, then run regression tests and native packaging checks. Avoid leaving both runtime systems in one entry point.

## Alpha/beta to stable

1. Determine the effective prerelease and local modifications; list all used API symbols and generator flags.
2. Select an exact stable release and inspect release notes across the entire gap, including security and platform changes.
3. Update matching CLI, module and npm runtime together where relevant. Keep existing lockfiles reproducible; do not delete them to hide a mismatch.
4. Compare the target CLI-generated template with the current project; migrate only required changes, including build tags. Replace obsolete flat APIs such as `app.NewWebviewWindowWithOptions` with `app.Window.NewWithOptions` only after confirming equivalent semantics.
5. Rebuild and regenerate bindings using the selected version; fix actual compiler/type errors and rerun full checks. Check Linux GTK4 migration, asset serving, runtime cancellation and event semantics.
6. Document incompatible behavior, intentional changes, preserved features, test evidence and rollback instructions.

## Stable upgrades

Use the project's effective module and release notes, not the skill baseline, as authority. List stable versions with `go list -m -versions github.com/wailsapp/wails/v3` and inspect official release notes. Do not choose a tag with alpha/beta/rc/nightly suffix for stable-only work. Read security advisories and versioned API, approve scope as required, synchronize CLI/runtime, regenerate, test, build and package. Report unresolved dependency conflicts rather than guessing.

Source: [official migration guide](https://wails.io/migration/v2-to-v3/).
