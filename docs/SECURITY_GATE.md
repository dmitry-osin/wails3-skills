# Security acceptance gate

The full distribution includes `.github/workflows/security.yml`, which runs Python requirement auditing with pip-audit 2.10.1, npm lock-based audits for example and TypeScript tooling and Go source reachability analysis with govulncheck v1.10.0 for default and production tags on Windows, Linux and macOS. Python and npm are scanned in a separate common job. The Go scan requires frozen Go dependencies; absent locks, resolution errors, unreachable vulnerability database, scan failures and reported vulnerabilities are not successful acceptance. These tools are pinned for this candidate; review tool and advisory currency before releases. Network scanners were not run successfully in this environment.

Automated scans alone do not authorize a release. Require a reviewed evidence record covering:

- Current upstream advisory ranges and residual mitigations; review [known issues](KNOWN_ISSUES.md) and [security advisories](SECURITY_ADVISORIES.md).
- Actual exposed service method inventory (reflection, generated bindings, HTTP handlers); no implicit authorization based on generator exclusion.
- Native negative tests for untrusted navigation, origin/frame handling, malformed calls and denied operations; no secrets in broadcasts or clipboard events.
- Production tag/build inspection: no MCP, debug control or development endpoints exposed; test actual binary rather than relying on tag names.
- Dependency scan result, exact lock hashes, tool versions, timestamp and platform coverage. Review scanner scope, including native libraries, WebView and third-party DLLs, which package scanners may miss.

Fail closed on unresolved applicable vulnerabilities or missing evidence. If an exception is necessary, require explicit owner approval, affected versions, rationale, compensating controls, expiry and tracked remediation; this candidate includes no automatic ignores. Branch protection/release approval must be configured by repository maintainers; a workflow file alone does not enforce it. Do not treat an unexecuted native test as a pass.

The [Windows acceptance wrapper](WINDOWS_ACCEPTANCE.md) (full distribution only) also scans the local frozen example in both Go configurations. It records blocked scans separately from scan failures; either prevents acceptance. The Windows runner uses the default native CGO-free build configuration (CGO_ENABLED=0), with CGO_ENABLED=1 only in the independent race test. The local Go scan follows the native build configuration; it is not evidence for other CGO/platform configurations. The CI matrix uses the same native CGO profile: 0 on Windows and 1 on Linux/macOS. Race tests enable CGO separately. The owner’s v1.2.4 Windows scans reported no findings in all five checked scopes, including TypeScript tooling; rerun for v1.3.0. Other platforms, revised CI and native IPC security tests remain unexecuted.
