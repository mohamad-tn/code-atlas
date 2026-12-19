# Changelog

All notable changes follow [Keep a Changelog](https://keepachangelog.com/) and [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [1.8.0] - 2026-12-19

### Added
- Add `atlas brief` for deterministic Markdown/JSON repository summaries with module, entry-point, risk, boundary and test guidance, plus a bounded `--max-chars` option.
- Add opt-in `atlas refresh` to create or update the uniquely marked brief block in root `AGENTS.md` or `CLAUDE.md`, preserving all surrounding content.
- `check` now reports shortest detected import/type-reference cycle paths and supports baselines so existing cycles and boundary violations do not fail checks.
- The GitHub Action preserves its boundary-only failure gate while still reporting cycles; baseline/config paths are sanitized in human-readable check output.
- Added Python/Node parity tests and documented cycle checks and baseline workflows in English, Arabic, the skill, and output schemas.
- Added English and Arabic accessibility statements and a dedicated public issue form for accessibility barriers.
- Add local Git-history and CODEOWNERS reviewer suggestions to PR summaries in Python and Node; `--no-reviewers` opts out, and no network calls are made.
- Resolve imports between uniquely named npm, Yarn and pnpm workspace packages using `package.json` exports, standard root entry fields and indexed package subpaths; preserve tsconfig alias precedence and Python/Node parity.
- Document workspace resolution formats and static-analysis limitations in both READMEs, the skill and references.
- Added an opt-in, zero-dependency MCP stdio server in Python and Node.js with read-only `impact`, `brief`, `context_slice` and `check` tools.
- Added modern and legacy MCP protocol support, Python/Node-parity protocol tests, and bilingual setup documentation. MCP sanitization has a 2,000-value work budget, a 1,000,000-byte input-line cap and a 400,000-byte serialized tool-payload cap.

### Improved
- Avoid recommending the full suite for documentation-only deltas (`*.md`, root `docs/**`, `LICENSE`) while keeping the recommendation for manifests and unindexed source files.
- Documented the refined recommendation in the Python and Node scanners, both READMEs, the skill and the output schema.

### Security
- Sanitize and cap repository-derived brief strings, including unpaired Unicode surrogates; suggested test commands are review-only and are never executed.

### Fixed
- Detect current `bun.lock` projects when suggesting tests and reject unsupported `brief` options consistently in Python and Node.
- Improved dashboard keyboard navigation, focus restoration, modal focus containment, localized control states and full-path file names.
- Raised light-theme muted and accent text colors to meet 4.5:1 contrast against declared page and card surfaces.
- Added required modern discovery and tool-list cache metadata, corrected client metadata validation, and aligned Python/Node handling of request IDs, boundary fallbacks and malformed input.

### Documentation
- Linked the accessibility statements from both READMEs and the Pages landing page, and synchronized the Pages demo and polyglot dashboard snapshots with the shared viewer.

## [1.7.0] - 2026-12-14

### Fixed
- Corrected `--since` path mapping when scanning a nested monorepo directory; Git's NUL-delimited paths are now scoped to the selected scan root.
- Preserved prior dependency edges for deleted indexed targets during impact analysis, so surviving dependents remain visible.

### Added
- Added `unmapped_changes` and `full_suite_recommended` to delta output. Missing manifest/unindexed paths and changes outside a nested scan root are explicit, and PR summaries advise broader validation rather than silently narrowing tests.
- Added regression coverage for sibling paths with matching local names, manifests, files outside the scan root, deletions, PR warnings and Python/Node parity.

### Documentation
- Documented community-reported test-impact risks and the conservative fallback in the skill, output schema and both READMEs.
- Added a sourced community research note distinguishing reported cases from prevalence data.

### Security

- Treat all scan output and repository content as untrusted data in SKILL.md, README, SECURITY.md and the CI template; agent steps only for trusted same-repository pull requests (Snyk W011).
- Add a `notice` field to `delta-pending.json`, cap event labels at 128 characters, and strip control and bidirectional characters from paths in Markdown output (Python and Node).
- Pin the documented Git install and GitHub Action to a full commit SHA, document SHA-256 verification of release ZIPs, and mark `v1` as a moving convenience tag (Snyk W012).
- `install_hooks.sh` now previews by default and installs only with `--yes`; it prints the exact block it adds and how to remove it (Snyk W013).
- Pass Action inputs to shell steps through environment variables, and escape boundary rule names and drift warnings in PR summaries (Python and Node).

## [1.6.0] - 2026-12-12

### Added
- Selectable scan-history views: per-scan cards, a change table and retained-scan counts, with the 20-set limit and non-Git scope disclosed.
- Risk and quality views for scored snapshot rankings, detected test paths and architecture warnings; list caps are disclosed and missing scores are not fabricated.
- Guided onboarding and signal-index views with source-linked navigation, plus human, impact/test and structured JSON export modes.
- Export copy/download actions and explicit truncation metadata for bounded symbol and indirect-impact lists.

### Improved
- Stored only allowlisted view-mode preferences; search text and selected paths remain local-memory-only.
- Clarified risk snapshot and test-path limitations in the dashboard, including that scores are not time trends and test paths are not coverage.
- Expanded keyboard-accessible controls and bilingual English/Arabic labels for new views.

### Documentation
- Explained Code Atlas's reusable, repository-grounded value compared with one-off AI-generated dashboards.
- Documented manual CLI and agent-assisted workflows, host-specific skill invocation (including `/code-atlas` support examples), and repository-scoped output lifecycle in both READMEs and `SKILL.md`.

## [1.5.0] - 2026-12-11

### Added
- Added a shared path-and-symbol search that filters the file browser and visible map results, with `/` and `Ctrl/⌘+K` shortcuts and Escape-to-clear behavior.
- Added accessible relationship-kind filters for imports, type references and events; the visible graph and direct relationship details follow the active filters.
- Added privacy-limited local preferences for language, audience, map mode, relationship filters and panel visibility. Search text and selected files are never persisted, and storage failures are ignored safely.

### Improved
- Refined the dashboard into a calmer workspace with compact summary metrics, a prominent search surface and a more restrained palette inspired by the supplied business-app reference.
- Improved small-screen layout and Arabic RTL handling, keeping the map primary on narrow screens while preserving access to the file browser.
- Added Node-backed behavior tests for search results, edge filters, keyboard shortcut targeting and malformed or unavailable browser storage.
- Refreshed the bilingual polyglot reports and Pages demo for v1.5.0.

## [1.4.3] - 2026-12-10

### Fixed
- Node.js scanning now uses prototype-safe maps and own-property checks for source-derived names, preventing C# identifiers such as `constructor` from crashing scans and preventing false Proto import matches.
- Added cross-language regression coverage for C# ABP-style projects, Go module paths, event labels, and Protocol Buffers imports, including Python/Node graph parity.

### Improved
- The standalone dashboard can collapse the file list and details panel, expand the graph into a keyboard-dismissible view, and keeps the header and tabs together on desktop.
- Added English and Arabic control labels, RTL-aware selection styling, and responsive layout behavior for the new controls.

## [1.4.2] - 2026-12-10

### Improved
- Dependency graphs now color-code import, type-reference, and event edges to match the legend.
- File-level relationships use a deterministic dependency-layer layout; parallel edge kinds are grouped and explained in the detail panel.
- Added explicit Fit and Reset view controls to make graph navigation easier.
- Made the polyglot example self-contained so its generated file links resolve, and refreshed the interactive demo and reports.

## [1.4.1] - 2026-12-09

### Added
- Complete English and Arabic setup guides for release downloads, skill installation, CLI installation, first-run onboarding, Windows CMD/PowerShell, and GitHub Actions.
- Explicit generated-file, Git, runtime, privacy, and troubleshooting guidance.
- Regenerated the polyglot example reports and demo dashboard for v1.4.1.

### Fixed
- Windows launchers now validate Node.js 18+ and Python 3.10+ before selecting a runtime, and fall back to an available supported runtime.
- Privacy and security wording now distinguishes raw source files/lines from extracted repository metadata, event labels, and optional notes.
- Documentation no longer claims generated files are universally added to `.gitignore` or that all source-derived strings are excluded from the graph.

## [1.4.0] - 2026-12-08

### Added
- Repository-orientation Markdown with clickable file and detected-symbol links; render also writes `CODE_ATLAS.html` at the repository root.
- Windows CMD and PowerShell launchers, plus an npm CLI package installable directly from this GitHub repository.
- More explicit onboarding and supported-language/framework documentation.

### Fixed
- GitHub Action `check_boundaries` now runs the boundary validator and requires a rules file when enabled.
- CI and tests cover renderer parity and release-version consistency.

### Changed
- Interactive bilingual dashboard now adapts to phone and tablet widths; its context grouping matches the Markdown report.
- Markdown context labels escape repository-derived markup, and Node handles special directory names such as `__proto__`.
- Runtime and scan limitations documented as static, heuristic, and extension-specific.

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
- No complete source lines or files stored; the graph includes extracted repository metadata, which can still be sensitive.
- Symlinks are never followed; `.gitignore` respected; 1 MB file cap; dashboard uses a strict CSP and text-only rendering.
