package main

import (
	"embed"
	"fmt"
	"io/fs"
	"log"
	"os"
	"runtime"

	frontendassets "example.com/wails-skill/desktop/internal/assets"
	"example.com/wails-skill/desktop/internal/desktopconfig"
	"example.com/wails-skill/desktop/internal/service"
	"github.com/wailsapp/wails/v3/pkg/application"
	"github.com/wailsapp/wails/v3/pkg/events"
)

//go:embed all:frontend/dist
var assets embed.FS

//go:embed tray.png
var trayIcon []byte

func init() {
	application.RegisterEvent[service.Progress]("demo:progress")
	application.RegisterEvent[string]("demo:native")
}

func main() {
	frontend, err := fs.Sub(assets, "frontend/dist")
	if err != nil {
		log.Fatal(err)
	}
	app := application.New(application.Options{
		Name:   "Wails Stable Example",
		Assets: application.AssetOptions{Handler: application.BundledAssetFileServer(frontend), Middleware: frontendassets.DesktopOptionalScript},
	})
	demo := service.New(func(p service.Progress) { app.Event.Emit("demo:progress", p) })
	app.RegisterService(application.NewService(demo))
	menu := app.Menu.New()
	demoMenu := menu.AddSubmenu("Demo")
	demoMenu.Add("Open preview").OnClick(func(_ *application.Context) {
		if existing, ok := app.Window.GetByName("preview"); ok {
			existing.Show()
			return
		}
		newWindow(app, "preview", "Preview", 560, 460)
	})
	addDesktopActions(app, demoMenu)
	demoMenu.Add("Quit").OnClick(func(_ *application.Context) { app.Quit() })
	app.Menu.Set(menu)
	window := newWindow(app, "main", "Wails Stable Example", 760, 540)
	// Enable the tray by default on validated Windows; other platforms remain opt-in.
	if desktopconfig.TrayEnabled(runtime.GOOS, os.Getenv("WAILS_EXAMPLE_TRAY")) {
		tray := app.SystemTray.New()
		tray.SetIcon(trayIcon)
		trayMenu := app.Menu.New()
		trayMenu.Add("Show").OnClick(func(_ *application.Context) { window.Show() })
		trayMenu.Add("Quit").OnClick(func(_ *application.Context) { app.Quit() })
		tray.SetMenu(trayMenu)
	}
	if err := app.Run(); err != nil {
		log.Fatal(err)
	}
}

func newWindow(app *application.App, name, title string, width, height int) *application.WebviewWindow {
	window := app.Window.NewWithOptions(application.WebviewWindowOptions{
		Name: name, Title: title, URL: "/", Width: width, Height: height,
		UseApplicationMenu: true, EnableFileDrop: true,
	})
	window.OnWindowEvent(events.Common.WindowFilesDropped, func(event *application.WindowEvent) {
		// Count files only: never open, log or transfer untrusted paths.
		details := event.Context().DropTargetDetails()
		if details == nil || details.ElementID != "drop-target" {
			return
		}
		app.Event.Emit("demo:native", fmt.Sprintf("Dropped files: %d", len(event.Context().DroppedFiles())))
	})
	return window
}

func addDesktopActions(app *application.App, menu *application.Menu) {
	menu.Add("Copy demo text").OnClick(func(_ *application.Context) {
		if !app.Clipboard.SetText("Wails stable example") {
			app.Event.Emit("demo:native", "Clipboard write failed")
			return
		}
		app.Event.Emit("demo:native", "Demo text copied")
	})
	menu.Add("Inspect clipboard length").OnClick(func(_ *application.Context) {
		text, ok := app.Clipboard.Text()
		if !ok {
			app.Event.Emit("demo:native", "Clipboard read failed")
			return
		}
		app.Event.Emit("demo:native", fmt.Sprintf("Clipboard bytes: %d", len(text)))
	})
	const accelerator = "CmdOrCtrl+Shift+F9"
	menu.Add("Enable demo global shortcut").OnClick(func(_ *application.Context) {
		err := app.GlobalShortcut.Register(accelerator, func() { app.Event.Emit("demo:native", "Global shortcut pressed") })
		if err != nil {
			app.Event.Emit("demo:native", "Shortcut registration failed")
			return
		}
		app.Event.Emit("demo:native", desktopconfig.ShortcutMessage(runtime.GOOS))
	})
	menu.Add("Disable demo global shortcut").OnClick(func(_ *application.Context) {
		if err := app.GlobalShortcut.Unregister(accelerator); err != nil {
			app.Event.Emit("demo:native", "Shortcut removal failed")
			return
		}
		app.Event.Emit("demo:native", "Shortcut removed")
	})
}
