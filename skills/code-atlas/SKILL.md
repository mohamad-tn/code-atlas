---
name: code-atlas
description: Offline, dependency-free code maps for AI coding agents. Use for repository onboarding even when no files changed, blast-radius analysis, test selection, session or PR summaries, and a living CODE_ATLAS.md plus interactive map. Runs on Python 3.10+ or Node.js 18+. Scans .py, .ts/.tsx/.mts/.cts, .js/.jsx/.mjs/.cjs, .cs, .go and .proto; framework labels are heuristic. English and Arabic.
license: MIT
metadata:
  version: "1.4.0"
  repository: https://github.com/mohamad-tn/code-atlas
---

# Code Atlas

Keep a local, incremental dependency graph in `.code-atlas/` and answer impact questions from it. The same map
also supports first-day repository exploration and does not require pending changes or a PR.

`SKILL_DIR` below is the folder that contains this file. Run commands from anywhere; pass the repository with `--root`.
Use `node SKILL_DIR/scripts/atlas.mjs …` or `python3 SKILL_DIR/scripts/atlas.py …`; both implementations emit
the same graph. From a GitHub clone, `npm install --global git+https://github.com/mohamad-tn/code-atlas.git#v1.4.0`
installs the `code-atlas` Node CLI. Windows users can run `SKILL_DIR/scripts/atlas.cmd` or `atlas.ps1`.

## Language

Reply in the user's language (`lang: en` or `lang: ar` overrides). Keep code symbols and paths as-is.
Pass `--lang ar` to `render` for Arabic reports.

## Commands

| Goal | Command |
| --- | --- |
| Build or refresh the graph (incremental, by SHA-256) | `atlas.py scan --root .` |
| Impact of a PR / branch | `atlas.py scan --root . --since origin/main --pr-summary atlas-pr.md` (includes risk score) |
| GitHub Action | `uses: mohamad-tn/code-atlas@v1` after a full-history checkout |
| What breaks if X changes, which tests to run | `atlas.py impact path/or/file-name --root .` (`--json`, `--depth N`) |
| Compact context before editing a file | `atlas.py slice path --root .` |
| Human report + offline dashboard | `atlas.py render --root . --lang en` → linked `CODE_ATLAS.md`, `CODE_ATLAS.html`, `.code-atlas/atlas.html` |
| Fail on layer boundary violations | `atlas.py check --root .` (needs `code-atlas.boundaries.json`) |

## Workflow

For onboarding, scan and render the repository even when there are no changes. Explain detected contexts, central files,
symbols and event paths. Separate detected relationships from project meaning that still requires reading source.

1. **Scan first, always.** Run `scan`. It prints `files / edges / reparsed`. It costs no model tokens.
2. **Read only the delta.** Open `.code-atlas/delta-pending.json`: changed files, their symbols, and the precomputed
   impact (`impacted`, `tests`, `untested_targets`). Read source only for files you must explain or edit.
3. **Answer the question.**
   - Impact / "what breaks": run `impact`, then report impacted files by distance, tests to run, and files no test
     reaches. Say plainly that edges are static and best-effort (dynamic imports, DI by string and reflection are missed).
   - Session or PR summary: per changed file give a one-line purpose, its impact, risks, and a short QA checklist.
     Tailor to the reader: PM (business effect), QA (what to test), developer (files, symbols, lines).
   - Before editing a shared file: run `slice` and respect its `used_by`, events and drift.
4. **Record understanding (optional).** When you learn what a file does, store a one-line summary in
   `graph.json` → `files[path].notes.en` / `.ar`. Edit only `notes`; everything else is regenerated.
5. **Render when asked** for a report, map or dashboard. Then add short prose to `CODE_ATLAS.md` if useful.

## Rules

- Never paste whole files or the whole graph into the conversation; quote the few nodes you need.
- Never invent edges, coverage or test results. If the graph does not show a link, say "not detected".
- `drift` warnings are heuristics; confirm by reading the code before calling something a violation.
- `.code-atlas/` and the root `CODE_ATLAS.html` are ignored by git by default. Do not commit them unless the user asks.
- `scripts/install_hooks.sh` requires Bash (including Git Bash on Windows). CMD and PowerShell launchers run the CLI but do not install hooks.
- Automation is opt-in: the Bash post-commit hook keeps existing hooks; `--uninstall` removes only its own block.
  and the GitHub Action `mohamad-tn/code-atlas@v1` (or `references/ci-pr-workflow.yml`). Ask before installing either.
- Risk scores are `reach + churn + untested` (0–100). Quote the formula; never invent a different meaning.

## References

- `references/output-schemas.md` — exact JSON formats.
- `references/framework-adapters.md` — what each stack detects and what to check by hand.
- `references/risk-score.md` — risk formula and levels.
- `references/boundaries.md` — architecture boundary config and CI.
- `references/ci-pr-workflow.yml` — GitHub Actions template.
