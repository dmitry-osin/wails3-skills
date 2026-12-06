# Linux-specific guidance
Baseline uses GTK4 and WebKitGTK 6.0. On Ubuntu 24.04 start with `libgtk-4-dev libwebkitgtk-6.0-dev build-essential pkg-config`; confirm packages for distribution. `pkg-config --modversion gtk4 webkitgtk-6.0`; enable CGO for the default native backend. GTK3 guidance applies only to older versions. Test Wayland/X11, compositor portals, tray and shortcuts on actual desktop; headless build is not native smoke. Keep experimental CGO-free opt-in. Avoid running desktop apps as root. Verify package dependencies and distribution-specific install/uninstall.

Baseline authority: https://pkg.go.dev/github.com/wailsapp/wails/v3@v3.1.0/pkg/application and https://github.com/wailsapp/wails/tree/v3.1.0/v3/examples. Examples and platform behavior must be verified before release.
