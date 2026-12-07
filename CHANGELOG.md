# Changelog

All notable changes follow [Keep a Changelog](https://keepachangelog.com/) and [Semantic Versioning](https://semver.org/).

## [1.3.0] - 2026-12-07

### Added
- **Architecture boundary rules:** `code-atlas.boundaries.json` (or `.code-atlas/boundaries.json`) with `from`/`deny` globs.
  New command `check` exits 1 on violations (Python/Node parity). PR reports list violations when a config exists.
  Action input `check_boundaries` fails the job when enabled. See [`boundaries.md`](skills/code-atlas/references/boundaries.md).

## [1.2.0] - 2026-12-07

### Added
- Real interactive dashboard: bilingual RTL, PM/QA/Dev role lenses, context map from scanned folders/edges,
  click-to-simulate blast radius, risk radar, session delta, and export tabs. Embedded risk index from the documented formula.
- Pages demo regenerated from a real scan of `tests/fixtures/polyglot` (no invented services, coverage, or file counts).

### Changed
- Offline viewer replaces the earlier minimal panel; still zero CDN, strict CSP, text-only rendering.

## [1.1.0] - 2026-12-07

### Added
- **Risk score (0–100)** for every changed file: `reach` (capped reverse deps) + `churn` (90-day commits) + `untested` (20 if no test reaches the file). Documented in [`risk-score.md`](skills/code-atlas/references/risk-score.md); shown in the PR impact report.
- **Reusable GitHub Action** [`mohamad-tn/code-atlas@v1`](action.yml): fork-safe PR comments (job summary always; sticky comment on same-repo PRs only).

### Changed
- CI workflow template now calls `uses: mohamad-tn/code-atlas@v1`.

## [1.0.0] - 2026-12-07

First public release, rebuilt from the original prototype.

### Added
- Dependency edges: JS/TS relative imports, `tsconfig`/`jsconfig` path aliases, `require()`, Python modules,
  Go packages under `go.mod`, Protobuf imports, C# type references, and event publisher → consumer links.
- Commands `impact` (blast radius, tests to run, untested changes), `slice` (agent context), `render`
  (`CODE_ATLAS.md` with Mermaid and an offline en/ar dashboard), and `scan --since <ref> --pr-summary` for PRs.
- Node.js twin with byte-identical output to the Python scanner, enforced by a parity test.
- Test suite on Linux, macOS and Windows; fixture repo covering every supported stack.
- Claude Code plugin marketplace manifest.

### Changed
- Graph schema 3.0.0 (`files` map, typed edges, per-language `notes`).
- Fork-safe PR workflow with pinned actions, job summary, and a sticky comment.
- `install_hooks.sh` keeps existing hooks, is idempotent, supports worktrees, submodules and `core.hooksPath`, and can uninstall.

### Removed
- Hard-coded demo dashboard and CDN dependencies; unbacked claims (coverage %, fixed token-savings figures).

### Security
- No source lines or literals stored (prevents secrets leaking into the atlas).
- Symlinks are never followed; `.gitignore` respected; 1 MB file cap; dashboard uses a strict CSP and text-only rendering.
