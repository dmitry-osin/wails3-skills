# Distribution profiles

Both archives use the same `wails3-stable/` top-level directory and exact skill version in `SKILL.md` and `versions.json`. Download from [GitHub Releases](https://github.com/dmitry-osin/wails3-skills/releases). The full archive is for maintainers; the skill archive is for use in application repositories.

| Content | Full | Skill |
|---|---|---|
| `SKILL.md`, `LICENSE`, `versions.json`, `README.md` | Yes | Yes |
| All technical references, API registry, acceptance/security guidance and historical evidence documents | Yes | Yes |
| Standalone example source, assets, four dependency locks, example unit/integration tests | Yes | Yes |
| Version inspector, profile validator, example verification, runtime helpers, pinned TypeScript tooling | Yes | Yes |
| Root skill-maintenance tests, release/CI workflows, Windows acceptance wrapper, upstream/external link audits, raw historical logs, changelog | Yes | No |
| `.git`, local approvals, logs, caches, `node_modules`, generated bindings/runtime, `frontend/dist`, executables | No | No |

## Install in a project

Extract `wails3-stable-skill.zip` into `.agents/skills/` in the application repository. The archive already contains `wails3-stable/`; do not add another nested folder. Use an agent-supported skills directory. OpenCode also supports `.opencode/skills/`. Keep the license and all supplied files together. Do not mix multiple copies of the same skill.

```powershell
New-Item -ItemType Directory -Force .agents/skills | Out-Null
Expand-Archive -LiteralPath .\wails3-stable-skill.zip -DestinationPath .agents/skills
```

For upgrades, review local changes and replace the old installed directory with a fresh extraction. Do not overlay a new archive onto an older installation that may contain obsolete files. Installing the skill does not execute code, download packages, or modify the application.

Optional integrity check (compare the digest to the corresponding entry in `SHA256SUMS.txt` from a trusted release):

```powershell
Get-FileHash .\wails3-stable-skill.zip -Algorithm SHA256
```

The checksums detect accidental corruption; they are not an independent signature or attestation.

## Use and validate

From the installed skill directory, with Python 3.10+ and the pinned validation dependencies installed in an appropriate environment:

```sh
python -m pip install -r requirements-dev.txt
python scripts/validate_skill.py --profile skill --installed
```

The `skill` profile checks metadata, instructions, license, manifest, API registry, local links and required agent files without demanding repository maintenance tests or CI. The `full` profile (default) continues to require all source-maintenance components. `--installed` additionally enforces the directory name. The validator checks required content; the archive builder separately enforces an exact member allowlist. Extra files generated locally are not automatically deleted.

Run the read-only version inspector with the application path, resolving the script path relative to the installed skill, for example from the application root:

```sh
python .agents/skills/wails3-stable/scripts/verify_versions.py --project . --frontend frontend
```

Choose `--bundled` only after verifying the asset handler/runtime imports. The standalone example has its own Go module; do not copy it over application files. The example verification script is available in both profiles; run it only in an authorized working copy of the skill because it generates assets and native build output. For full Windows acceptance and upstream maintenance, extract the full archive separately. Refer to [example instructions](../examples/desktop/README.md) and [Windows acceptance](WINDOWS_ACCEPTANCE.md).

## Build locally (full distribution only)

```sh
python -m pip install -r requirements-dev.txt
python scripts/validate_skill.py
python scripts/run_regressions.py
python scripts/build_release.py
```

Outputs in `release-dist/`: `wails3-stable-full.zip`, `wails3-stable-skill.zip`, `SHA256SUMS.txt`. Specify `--output-dir` to change the destination, or `--tag v1.3.1` to enforce the exact current release version. The builder uses explicit paths from `scripts/package_contract.py`, rejects missing/empty files and symlinks in selected paths, validates each staged tree and verifies ZIP membership and CRC before replacing the three local output files. It does not recursively archive a working directory. Identical source bytes and the same compression implementation produce repeatable archives. Newly introduced delivery files must be added to the allowlist. The builder does not run native builds or publish anything.

## GitHub Releases (maintainers)

Commit the source changes, run the normal CI gates, review the results, and create a release for the exact `v<skill-version>` tag. For this edition: `v1.3.1`. The normal validation workflow verifies packaging on push/PR without publishing. `Publish skill distributions` runs on published release events and uploads the two archives plus checksums to the existing release. It checks the version/tag, runs validation and Python regressions, and checks existing asset bytes before uploading missing assets. It will not silently overwrite assets, change tags, create releases, or bypass a failed packaging gate. The source archive GitHub creates automatically is not the installable skill archive. Native matrix, security scans and smoke tests are separate release criteria; the packaging workflow does not claim their success.

For repositories with [immutable releases](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases), assets must be attached before publishing. Create the tag and draft release first, then manually run `Publish skill distributions` on that tag (`gh workflow run release.yml --ref v1.3.1`). The workflow must exist on the default branch. Verify the three attached files, then publish. On an already published immutable release, missing assets cannot be attached; do not weaken immutability to bypass the restriction. If an existing asset differs, review the difference and use a new version or explicitly repair the draft before publishing. The workflow needs `contents: write` for the release job, not a personal token. It only operates on a tag, never on a pull request.
