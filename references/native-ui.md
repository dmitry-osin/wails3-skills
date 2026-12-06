# Native UI and event patterns

## Windows

Create named windows through `app.Window.NewWithOptions`. Retain the returned window when ownership is clear or use the manager's lookup API with its actual return signature. Make close, hide, show and application quit distinct. Validate multiple-window behavior, restoration, DPI changes, focus, keyboard navigation and multi-monitor placement. For close interception, use `window.RegisterHook(events.Common.WindowClosing, ...)` with `*application.WindowEvent` and `Cancel()` if needed; avoid a confirmation loop on programmatic re-close. Verify hooks and callbacks on the target OS.

## Events

```go
type Progress struct {
    Completed int `json:"completed"`
}

func init() {
    application.RegisterEvent[Progress]("job:progress")
}
```

Emit with `app.Event.Emit("job:progress", Progress{Completed: 1})`. Register once; duplicate registrations can panic. Payload type must match precisely, including pointer/value differences. Use `app.Event.On` for Go listeners. In frontend code using the npm runtime:

```ts
import { Events } from "@wailsio/runtime";

const unsubscribe = Events.On("job:progress", (event) => {
    console.log(event.data);
});
// Call during component or window cleanup.
unsubscribe();
```

Use generated typed event names where emitted by the project's generator. Inspect its actual output rather than guessing constants. Subscribe before starting a job, use operation IDs for overlapping work, batch or throttle high-frequency updates, and avoid sending secrets. Treat frontend-emitted events as untrusted. Native events come from `github.com/wailsapp/wails/v3/pkg/events`; check platform availability.

## Dialogs

```go
path, err := app.Dialog.SaveFile().SetFilename("report.json").PromptForSingleSelection()
if err != nil {
    return err
}
if path == "" {
    return nil
}
// Validate the selected destination before writing.
```

The excerpt belongs in an error-returning operation after app startup. A blank result is not proof of a failure or a valid destination. Test cancellation, permission denial and Unicode paths. Attach dialogs to the intended window using the versioned API when necessary. Do not simulate confirmation by silently picking a file.

## Menus, tray and other platform facilities

Use `app.Menu`, `app.SystemTray`, and the appropriate managers for native menus, clipboard, screen information and browser opening. Consult the pinned package signatures and tagged examples before adding each feature; no speculative API names. Implement tray quit explicitly and distinguish background mode from an application with zero windows. Use platform-specific files/build constraints for unsupported capabilities; return clear errors rather than pretending success. Test shortcuts, tray availability, menus and dialogs in real sessions.

Sources: [manager API](https://wails.io/concepts/manager-api/), [versioned API](https://pkg.go.dev/github.com/wailsapp/wails/v3@v3.1.0/pkg/application), [tagged examples](https://github.com/wailsapp/wails/tree/v3.1.0/v3/examples).

## Event cancellation and routing

`EventManager.Emit` returns a cancellation flag, not a delivery acknowledgement. A typed payload mismatch also cancels the event and reports through the application's error handler. Do not interpret false as a failure. `window.EmitEvent` must not be assumed private; test cross-window delivery and never transmit confidential data relying on window routing. For details see [events](events.md).
