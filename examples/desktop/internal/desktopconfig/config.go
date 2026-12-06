// Package desktopconfig defines the demo's platform-specific UI defaults.
package desktopconfig

// TrayEnabled enables the Windows demo tray unless explicitly disabled.
// Other desktops must opt in; their tray availability has not been validated.
func TrayEnabled(goos, setting string) bool {
	switch setting {
	case "1":
		return true
	case "":
		return goos == "windows"
	default:
		return false
	}
}

// ShortcutMessage reports a request, not verified delivery or OS approval.
func ShortcutMessage(goos string) string {
	if goos == "darwin" {
		return "Shortcut requested: Cmd+Shift+F9. Press to verify."
	}
	return "Shortcut requested: Ctrl+Shift+F9. Press to verify."
}
