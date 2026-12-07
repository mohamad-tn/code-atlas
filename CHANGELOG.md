# Changelog

All notable changes follow [Keep a Changelog](https://keepachangelog.com/) and [Semantic Versioning](https://semver.org/).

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
