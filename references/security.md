# Security and release checklist

A WebView is not a sandbox boundary for privileged Go bindings. A compromised renderer may call exposed methods. Treat IPC input as untrusted even for local applications.

- Expose minimal capability-specific methods. Validate types, sizes, paths, URL schemes and business invariants in Go. For filesystem access, constrain roots where appropriate, handle traversal and symlinks, avoid time-of-check/time-of-use assumptions, and use safe write/replace operations. Do not expose general shell execution. For approved process operations, use fixed executable paths and separate validated arguments; avoid shell interpolation.
- Prefer embedded trusted frontend assets. Avoid remote pages, untrusted iframes, unsafe HTML injection and arbitrary script execution in privileged windows. Use an appropriately restrictive CSP tested with the pinned runtime; do not invent a universal Wails CSP. Validate external URLs and use the native external-browser capability rather than privileged navigation.
- Keep tokens, credentials and signing keys out of frontend state, generated bindings, events and logs. Apply least privilege; do not require administrator privileges by default.
- Use cancellation, deadlines, size limits and concurrency control for expensive calls. Treat UI authorization as advisory; enforce sensitive operations on the Go side. Avoid leaking stack traces and paths through errors.
- For custom HTTP handlers or server mode, apply authentication, authorization, CSRF/origin protection and explicit listen-address controls as appropriate. Do not rely on loopback alone as authentication. Test the actual deployment configuration.
- Review Wails advisories for the exact release and its Go/npm dependencies. Wails v3.0.0 release notes identify a partially addressed cross-origin issue (GHSA-2p5f-2gx8-mh8m); confirm status for the selected version rather than assuming stable means vulnerability-free. If a fixed stable tag is unavailable, constrain affected functionality and document residual risk; do not silently select a nightly.
- Run `govulncheck ./...` where installed and the package manager's audit command; inspect findings and reachability. Verify release builds do not enable debug MCP, dev servers or unnecessary diagnostic surfaces. Use signed packages and authenticated update metadata where applicable; test rollback and recovery. Do not design a custom updater unless justified.

Sources: [Wails security advisories](https://github.com/wailsapp/wails/security/advisories), [release notes](https://github.com/wailsapp/wails/releases/tag/v3.0.0).

## Explicit release gates

Audit `reflect.TypeOf(service)` exported/promoted methods, generator output, configured aliases and dispatch behavior. Treat `//wails:ignore` as a generation directive only. Use separate unregistered adapters. Check [advisory review](../docs/SECURITY_ADVISORIES.md), not merely a version number. Do not run MCP against real user data; disable `WAILS_MCP`, remove `mcp` tags and verify release binaries. Reject unexpected network exposure. A dependency scanner failure or unavailable advisory feed is UNKNOWN, not clean.
