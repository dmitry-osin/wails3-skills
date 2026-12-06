# Application composition and services

Baseline: Wails v3.1.0. Verify against the effective project module before modifying code.

## Minimal entry point

The following `main.go` is a source-level example, not a precompiled project. Start from the pinned CLI template so its frontend and Taskfiles are present. Build `frontend/dist` before compiling. Replace the starter service with this one and regenerate bindings; remove duplicate `main` or service declarations.

```go
package main

import (
    "embed"
    "errors"
    "log"
    "strings"

    "github.com/wailsapp/wails/v3/pkg/application"
)

//go:embed all:frontend/dist
var assets embed.FS

type GreetService struct{}

func (*GreetService) Greet(name string) (string, error) {
    name = strings.TrimSpace(name)
    if name == "" {
        return "", errors.New("name is required")
    }
    if len(name) > 256 {
        return "", errors.New("name is too long")
    }
    return "Hello, " + name, nil
}

func main() {
    app := application.New(application.Options{
        Name: "Example",
        Services: []application.Service{
            application.NewService(&GreetService{}),
        },
        Assets: application.AssetOptions{
            Handler: application.AssetFileServerFS(assets),
        },
    })
    app.Window.NewWithOptions(application.WebviewWindowOptions{
        Name: "main",
        Title: "Example",
        URL: "/",
        Width: 1024,
        Height: 768,
    })
    if err := app.Run(); err != nil {
        log.Fatal(err)
    }
}
```

## Suggested layout (adapt to size)

```text
myapp/
  main.go
  internal/
    domain/       # Pure types and rules
    usecase/      # Business operations
    storage/      # Persistence adapters
    desktop/      # Native adapters and services
  frontend/
    src/
    bindings/     # Generated output; location depends on project
  build/
  Taskfile.yml
  go.mod
```

For simple apps a few Go files may suffice. Keep Wails-dependent operations out of the domain. Test native interactions through fake implementations of consumer-defined interfaces. Prefer `Options.Services` when dependencies are available at construction. For a service needing the app instance, create the app and then use `app.RegisterService` before `Run`, or use a narrow injected adapter. Check the registration result/handler as supported by the pinned API. Do not create a second app to solve dependency wiring.

## Lifecycle

Optional service hooks have signatures `ServiceStartup(ctx context.Context, options application.ServiceOptions) error` and `ServiceShutdown() error`. Use the startup context for background tasks. Startup failure propagates from `Run`; the failing startup hook must roll back its own partial acquisitions because its shutdown hook cannot be relied on. Previously initialized services shut down in reverse registration order, after app shutdown hooks. Never destroy shared dependencies in those hooks before their consumers stop. See [lifecycle](lifecycle.md). Do not use exported helper methods named `Startup` or `Shutdown` as substitutes: those can become bindings. Ensure shutdown cancels and joins owned workers with an explicit bounded policy. Keep resources alive until their dependent services stop.

## Native dependencies

Example interface for testable dialog behavior:

```go
type FilePicker interface {
    PickSavePath(defaultName string) (string, error)
}
```

Implement in desktop adapter, fake in use-case tests. Do not hold a mutex while waiting for a native dialog. If a capability must run on the UI thread, inspect its exact Wails implementation and dispatch API; do not guess thread affinity or write blanket goroutine wrappers.

Sources: versioned [application API](https://pkg.go.dev/github.com/wailsapp/wails/v3@v3.1.0/pkg/application), [binding example](https://github.com/wailsapp/wails/tree/v3.1.0/v3/examples/binding).
