# Security advisory register

Snapshot reviewed 2026-12-05. Affected/fixed ranges below are from the repository advisory pages; scope is Wails, not the entire dependency graph. A stable version after a listed patched version is expected to contain the fix; no exploit/regression test was run here. Verify effective module versions and current upstream advisories before release.

| Advisory | Module | Affected | Fixed | Required control |
|---|---|---|---|---|
| [GHSA-vfcr-9mmf-hc6m](https://github.com/wailsapp/wails/security/advisories/GHSA-vfcr-9mmf-hc6m) | v3 | before 3.0.0-beta.31 | 3.0.0-beta.31 | trusted main frame only |
| [GHSA-c8qg-xhgr-798r](https://github.com/wailsapp/wails/security/advisories/GHSA-c8qg-xhgr-798r) | v3 / v2 | before beta.31 / before 2.17.0 | 3.0.0-beta.31 / 2.17.0 | no shell interpolation in notifications |
| [GHSA-vwx8-cwg4-xx23](https://github.com/wailsapp/wails/security/advisories/GHSA-vwx8-cwg4-xx23) | v3 | before 3.0.0-beta.31 | 3.0.0-beta.31 | use trusted templates; review build scripts |
| [GHSA-r7hq-45w4-mfcx](https://github.com/wailsapp/wails/security/advisories/GHSA-r7hq-45w4-mfcx) | v3 | before 3.0.0-beta.31 | 3.0.0-beta.31 | authenticated server mode; CSRF tests |
| [GHSA-cv6g-2vcq-wcvx](https://github.com/wailsapp/wails/security/advisories/GHSA-cv6g-2vcq-wcvx) | v3 | before 3.0.0-beta.8 | 3.0.0-beta.8 | restrict WebSocket origins and authentication |
| [GHSA-cjw4-96p8-36wh](https://github.com/wailsapp/wails/security/advisories/GHSA-cjw4-96p8-36wh) | v2 | before 2.17.0 | 2.17.0 | migration/dependency review |
| [GHSA-3vcq-4frm-47ph](https://github.com/wailsapp/wails/security/advisories/GHSA-3vcq-4frm-47ph) | v2 | before 2.17.0 | 2.17.0 | inspect templates before execution |
| [GHSA-qg59-r6hv-pvm6](https://github.com/wailsapp/wails/security/advisories/GHSA-qg59-r6hv-pvm6) | v2 | before 2.17.0 | 2.17.0 | development endpoint not exposed |
| [GHSA-47hv-j4px-h3c9](https://github.com/wailsapp/wails/security/advisories/GHSA-47hv-j4px-h3c9) | v2 | 2.0.0 through before 2.13.0 | 2.13.0 | exact origin rules |
| [GHSA-r5j2-ghh9-2jqw](https://github.com/wailsapp/wails/security/advisories/GHSA-r5j2-ghh9-2jqw) | v2 Linux | through 2.17.0 | 2.17.1 | no untrusted frames; v3 not reproduced in advisory |
| [GHSA-2p5f-2gx8-mh8m](https://github.com/wailsapp/wails/security/advisories/GHSA-2p5f-2gx8-mh8m) | v3 | exact range not retrievable | v3.0.0 notes partial mitigation; full fix unknown | no untrusted child frames or privileged external navigation; review residual risk |

[Official list](https://github.com/wailsapp/wails/security/advisories) and [release notes](https://github.com/wailsapp/wails/releases/tag/v3.0.0). Dependency vulnerability scanning (`govulncheck`, npm audit if relevant) requires live network and exact resolved dependencies. Not run in this environment. No claim of vulnerability-free status. Add native negative origin tests and inspect authorized service methods before release. Never run untrusted template scripts or arbitrary MCP operations.

Version 1.2.0 adds the [security gate](SECURITY_GATE.md); scanner configuration is implemented, but no successful network scan is recorded. Keep the unresolved GHSA-2p5f-2gx8-mh8m risk separate from scan results.
