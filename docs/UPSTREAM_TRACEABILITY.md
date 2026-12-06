# Upstream traceability

Reviewed 2026-12-05; complete immutable repository snapshot is BLOCKED. GitHub DNS and Go proxy resolution failed locally; web GitHub tree/API endpoints were inaccessible. The publicly indexed skill texts and gophers references are available. No invented commit IDs. In the full distribution, `python scripts/upstream_snapshot.py --spf13 <local-checkout> --gophers <local-checkout>` prints immutable HEADs and hashes; compare every tracked relevant file against this matrix before claiming parity. The script checks configured origin, mandatory skill and license paths, and known gophers references; reads tracked blobs from one resolved commit, rejects symlinks/gitlinks in relevant trees, and hashes each file. A local remote URL is not proof of authenticity: compare the chosen commit with trusted upstream before asserting provenance. This is a topic-level matrix, not a byte-for-byte import.

| Upstream source or topic | Destination | Evidence |
|---|---|---|
| spf13 version identification | SKILL.md, migration.md | public index, partial source |
| spf13 v2/v3 split | migration.md | public index |
| spf13 version pinning, managers, bindings | building.md, application.md, bindings.md | prior review + public index |
| gophers skill workflow and version detection | SKILL.md, migration.md | registry text |
| gophers service contract, native adapter, lifecycle | application.md, lifecycle.md, concurrency.md, bindings.md | registry text |
| gophers events, dialogs and windows | native-ui.md, events.md, windows.md | registry text |
| gophers assets, verification | assets-http.md, testing.md | registry text |
| gophers frontend reference generation and errors | bindings.md | registry text |
| gophers frontend runtime, events, fake tests | bindings.md, events.md, testing.md | registry text |
| gophers build reference, tags, manual build | building.md, platforms/linux.md | registry text |
| gophers server mode | assets-http.md, building.md | registry text |
| gophers example sources and tests | examples/desktop | independent equivalent; full original tree not retrieved |
| gophers v2 material | migration.md | not complete; v2-only guidance intentionally excluded from stable skill |
| license and notices | LICENSE, sources.md | original attribution retained; upstream notices need full tree check |

Source snapshots: [spf13 indexed skill](https://www.skills.sh/spf13/go-skills/wails), [gophers SKILL](https://tessl.io/registry/tpscloud/gophers/files/skills/wails3/SKILL.md), [building](https://tessl.io/registry/tpscloud/gophers/files/skills/wails3/references/building.md), [frontend](https://tessl.io/registry/tpscloud/gophers/files/skills/wails3/references/frontend.md). No upstream examples copied verbatim; original independent implementation.
