---
name: code-atlas
description: Incremental, dependency-aware code map for AI coding agents. Use when the user asks what breaks if a file changes (blast radius / impact analysis), which tests to run for a change, what an agent session or PR changed, how features, files, services and events connect, to onboard someone to a codebase, or to keep a living CODE_ATLAS.md and interactive architecture map. Works offline with zero dependencies (Python 3.10+ or Node 18+) on TypeScript/JavaScript, Next.js, Angular, React, Python, C#/.NET/ABP, Go and Protobuf. Answers in English or Arabic.
license: MIT
metadata:
  version: "1.3.0"
  repository: https://github.com/mohamad-tn/code-atlas
---

# Code Atlas

Keep a local, incremental dependency graph in `.code-atlas/` and answer impact questions from it, so you read
only the files that matter instead of the whole repository.

`SKILL_DIR` below is the folder that contains this file. Run commands from anywhere; pass the repo with `--root`.
Use `python3 SKILL_DIR/scripts/atlas.py …`; if Python is missing use `node SKILL_DIR/scripts/atlas.mjs …` (same
commands, same output).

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
| Human report + offline dashboard | `atlas.py render --root . --lang en` → `CODE_ATLAS.md`, `.code-atlas/atlas.html` |
| Fail on layer boundary violations | `atlas.py check --root .` (needs `code-atlas.boundaries.json`) |

## Workflow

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
- `.code-atlas/` ignores itself in git by default. Do not commit it unless the user asks.
- Automation is opt-in: `scripts/install_hooks.sh` (post-commit refresh, keeps existing hooks; `--uninstall` removes it)
  and the GitHub Action `mohamad-tn/code-atlas@v1` (or `references/ci-pr-workflow.yml`). Ask before installing either.
- Risk scores are `reach + churn + untested` (0–100). Quote the formula; never invent a different meaning.

## References

- `references/output-schemas.md` — exact JSON formats.
- `references/framework-adapters.md` — what each stack detects and what to check by hand.
- `references/risk-score.md` — risk formula and levels.
- `references/boundaries.md` — architecture boundary config and CI.
- `references/ci-pr-workflow.yml` — GitHub Actions template.
