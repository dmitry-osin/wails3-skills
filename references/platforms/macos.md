# macOS-specific guidance
Use matching Xcode command line tools and target architecture; test native WebKit and the app bundle, menu roles, tray, dock activation, close-last-window behavior and privacy prompts. Run app loop on main thread. Verify signing/notarization and entitlements for distribution; do not disable platform protections. Keep private APIs out of release unless explicitly approved and compatible with distribution. Cross-build success does not prove a signed native bundle launches. Test Intel/Apple Silicon targets separately where supported.

Baseline authority: https://pkg.go.dev/github.com/wailsapp/wails/v3@v3.1.0/pkg/application and https://github.com/wailsapp/wails/tree/v3.1.0/v3/examples. Examples and platform behavior must be verified before release.
