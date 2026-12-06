# Provenance and evidence

Reviewed 2026-12-05. The stable baseline v3.1.0 is dated 2026-11-01; v3.2.0 nightly tags are not stable. This is an independently authored synthesis of the two supplied skills, not a vendored snapshot or line-by-line fork. The upstream SKILL.md files and the explicitly linked gophers building reference were accessible, but their complete repository trees and commit SHAs were not retrieved. Original examples were not executed here.

## Upstream skills (MIT)

- [Steve Francia — go-skills/wails](https://github.com/spf13/go-skills/blob/main/wails/SKILL.md): version detection, service adapters, manager API, lifecycle, embedded assets, exact version discipline. [License](https://github.com/spf13/go-skills/blob/main/LICENSE).
- [John Deatherage — gophers/skills/wails3](https://github.com/tpscloud/gophers/blob/main/skills/wails3/SKILL.md): service contracts, native capability interfaces, concurrency, typed events, native verification. [Building reference](https://github.com/tpscloud/gophers/blob/main/skills/wails3/references/building.md). [License](https://github.com/tpscloud/gophers/blob/main/LICENSE).

## Version-specific authority

- [Wails v3.1.0 source](https://github.com/wailsapp/wails/tree/v3.1.0)
- [Wails v3.1.0 module](https://github.com/wailsapp/wails/blob/v3.1.0/v3/go.mod)
- [Wails v3.1.0 application API](https://pkg.go.dev/github.com/wailsapp/wails/v3@v3.1.0/pkg/application)
- [Wails v3.1.0 tagged examples](https://github.com/wailsapp/wails/tree/v3.1.0/v3/examples)
- [Wails v3.1.0 npm runtime](https://github.com/wailsapp/wails/tree/v3.1.0/v3/internal/runtime/desktop/@wailsio/runtime)
- [v3.1.0 announcement](https://wails.io/blog/wails-v3-1-released/)
- [Changelog](https://wails.io/changelog/)
- [December 2026 update](https://wails.io/blog/monthly-update-december-2026/)
- [Migration](https://wails.io/migration/v2-to-v3/)
- [First app](https://wails.io/getting-started/your-first-app/)
- [Platform status](https://wails.io/status/)
- [Security advisories](https://github.com/wailsapp/wails/security/advisories)
- [Agent Skills specification](https://agentskills.io/specification)

Live docs can describe a future or older version; the effective module source, matching template and generated output decide actual signatures. Revalidate each claim when versions differ. The tagged Go module and runtime manifests, application API signatures, release notes and official migration/build docs were inspected. Native execution and full dependency compilation were not performed; the available local Go is 1.23.2, below Wails 3 requirements.

## v1.1.0 extension

The gophers frontend reference was additionally retrieved from [the registry](https://tessl.io/registry/tpscloud/gophers/files/skills/wails3/references/frontend.md); the stable version-specific API and [CLI flags](https://pkg.go.dev/github.com/wailsapp/wails/v3@v3.1.0/internal/flags) were consulted. Complete upstream commit inventory remains unavailable. See [traceability](../docs/UPSTREAM_TRACEABILITY.md) and [API register](../docs/API_COMPATIBILITY.md). Local pure Go packages and frontend logic were tested independently; native Wails execution was not performed.

## v1.2.0 audit sources

- [Versioned application API](https://pkg.go.dev/github.com/wailsapp/wails/v3@v3.1.0/pkg/application) — menu inheritance, clipboard, shortcuts and drop event types.
- [Versioned event package](https://pkg.go.dev/github.com/wailsapp/wails/v3@v3.1.0/pkg/events) and [file-drop example](https://github.com/wailsapp/wails/blob/v3.1.0/v3/examples/drag-n-drop/main.go) — event constant and context.
- [Cancellation implementation](https://github.com/wailsapp/wails/blob/v3.1.0/v3/internal/runtime/desktop/%40wailsio/runtime/src/cancellable.ts) — actual cancellation promise contract.
- [Windows teardown issue #6645](https://github.com/wailsapp/wails/issues/6645) and [Smart App Control issue #6640](https://github.com/wailsapp/wails/issues/6640) — distinct upstream reports, not locally reproduced.
- [Go vulnerability tooling](https://go.dev/doc/security/vuln/) and [pip-audit](https://pypi.org/project/pip-audit/2.10.1/) — scanner documentation.
