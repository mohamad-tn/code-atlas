# Code Atlas

[English](README.md) | [العربية](README.ar.md)

**Know what breaks before you merge.** Code Atlas is an [Agent Skill](https://agentskills.io) and zero-dependency CLI
that keeps an incremental dependency graph of your repo, so AI coding agents (and people) can answer
*"what does this change affect, and which tests should run?"* without reading the whole codebase.

[![CI](https://github.com/mohamad-tn/code-atlas/actions/workflows/ci.yml/badge.svg)](https://github.com/mohamad-tn/code-atlas/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/mohamad-tn/code-atlas)](https://github.com/mohamad-tn/code-atlas/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.10+ | Node 18+](https://img.shields.io/badge/runtime-Python%203.10%2B%20%7C%20Node%2018%2B-informational)
![Dependencies: 0](https://img.shields.io/badge/dependencies-0-success)

```text
$ python3 atlas.py scan
[code-atlas] files=262 edges=233 reparsed=3 added=0 modified=3 deleted=0

$ python3 atlas.py impact format.ts
Impact of web/lib/format.ts (depth 3): 2 files, 1 tests
  [1] web/lib/cart.ts
  [2] web/app/checkout/page.tsx
  [test] web/tests/cart.test.ts
```

## Why

AI agents write code faster than anyone can review it. The hard questions are about **reach**: who imports this,
which event handlers fire, which tests cover it. Agents usually guess, or burn tokens reading everything.
Code Atlas answers from a local graph, deterministically, in well under a second, and only re-parses files whose
SHA-256 changed.

| You get | How |
| --- | --- |
| **Blast radius** of any file | reverse dependencies by distance (imports, C# type refs, event pub/sub) |
| **Tests to run** and **untested changes** | test files reachable from the change; changed files no test reaches |
| **PR impact comment** | `scan --since <base>` + a ready GitHub Actions workflow (fork-safe) |
| **Context slice** for the agent | ~200–600 tokens per file: symbols, deps, users, events, drift |
| **Architecture drift hints** | client code importing server-only modules, components calling `HttpClient`, AppServices holding a `DbContext` |
| **Boundary rules (CI)** | `code-atlas.boundaries.json`: layer X must not depend on Y; `check` exits 1 on violations |
| **Reports** | `CODE_ATLAS.md` with Mermaid, and an offline interactive dashboard (en/ar, RTL) with PM/QA/Dev role lenses, a real context map, blast-radius simulation, and a risk radar |

Stacks: TypeScript/JavaScript (relative imports, `tsconfig` path aliases, `require`), Next.js, Angular, React,
Node servers, Python, C#/.NET/ABP, Go (module packages) and Protobuf. Python and Node.js implementations produce
byte-identical graphs, verified in CI on Linux, macOS and Windows.

See a generated example: [`examples/polyglot`](examples/polyglot) · [live dashboard](https://mohamad-tn.github.io/code-atlas/demo/).

## Install

The skill lives in [`skills/code-atlas`](skills/code-atlas). Pick your agent:

| Agent | Install |
| --- | --- |
| Any agent (skills CLI) | `npx skills add mohamad-tn/code-atlas` |
| Claude Code (plugin) | `/plugin marketplace add mohamad-tn/code-atlas` then `/plugin install code-atlas@code-atlas` |
| Claude Code (manual) | copy `skills/code-atlas` to `~/.claude/skills/code-atlas` or `.claude/skills/` in a project |
| Cursor | copy `skills/code-atlas` to `.cursor/skills/code-atlas` (project) or `~/.cursor/skills/` |
| OpenAI Codex | copy `skills/code-atlas` to `~/.codex/skills/code-atlas` or `.agents/skills/` in a project |
| GitHub Copilot | copy `skills/code-atlas` to `.github/skills/code-atlas` |

```bash
git clone --depth 1 https://github.com/mohamad-tn/code-atlas /tmp/code-atlas
cp -r /tmp/code-atlas/skills/code-atlas ~/.claude/skills/   # or your agent's skills folder
```

Then ask your agent: *"What breaks if I change `OrderAppService`?"*, *"Summarize what this session changed and what QA should test"*,
or *"حدّث أطلس الكود واعرض نطاق تأثير آخر تعديل"*.

## Use without an agent

```bash
A=skills/code-atlas/scripts
python3 $A/atlas.py scan   --root .                       # or: node $A/atlas.mjs scan --root .
python3 $A/atlas.py impact src/lib/cart.ts --root .       # --json, --depth N
python3 $A/atlas.py slice  src/lib/cart.ts --root .       # writes .code-atlas/context-slice.json
python3 $A/atlas.py render --root . --lang ar             # CODE_ATLAS.md + .code-atlas/atlas.html
python3 $A/atlas.py check  --root .                       # fail if code-atlas.boundaries.json is violated
python3 $A/atlas.py scan   --root . --since origin/main --pr-summary atlas-pr.md
```

**Automation (opt-in):** `bash $A/install_hooks.sh` adds a background post-commit refresh. It keeps any existing
hook, is idempotent, supports worktrees and `core.hooksPath`, and `--uninstall` removes only its own block.

**GitHub Action (PR impact + risk):**

```yaml
# .github/workflows/code-atlas.yml
- uses: actions/checkout@v4
  with: { fetch-depth: 0 }
- uses: mohamad-tn/code-atlas@v1
```

Writes a sticky PR comment with blast radius, tests to run, and a **documented risk score**
(`reach + churn + untested`, see [`risk-score.md`](skills/code-atlas/references/risk-score.md)).
Fork PRs get the job summary only (no comment write). Or copy
[`ci-pr-workflow.yml`](skills/code-atlas/references/ci-pr-workflow.yml).

## How it works

1. List files with `git ls-files` (respects `.gitignore`), skip symlinks, vendored/build folders and files over 1 MB.
2. Hash each file; re-parse only new or changed ones with small, tested regex extractors.
3. Resolve imports to files and match event publishers to consumers; store the graph in `.code-atlas/graph.json`.
4. Write `delta-pending.json` (changed files + precomputed impact): the only thing the agent has to read.

Formats: [`output-schemas.md`](skills/code-atlas/references/output-schemas.md) · per-stack details:
[`framework-adapters.md`](skills/code-atlas/references/framework-adapters.md).

## Honest limits

- Static and regex-based, not a compiler: dynamic imports, DI by string, reflection and generated code are missed.
  Treat edges as strong hints. The agent is told to say "not detected" rather than guess.
- No coverage percentages: "tests to run" means test files that reach the change through the graph.
- Package-level imports of other workspaces (e.g. `@acme/ui` in a monorepo) resolve only through `tsconfig` paths.

## Privacy and security

Runs fully offline; no network calls, no telemetry. The graph stores file paths, symbol names and line numbers,
**never source lines or string literals**, so secrets in code do not reach the atlas. `.code-atlas/` ignores itself in
git by default. The dashboard has a strict CSP, loads nothing remote and renders all data as text.
See [SECURITY.md](SECURITY.md).

## Compared with

| Tool | Focus | Code Atlas difference |
| --- | --- | --- |
| Aider repo map | ranked symbol map for prompts | impact/tests/PR report, incremental, works in any agent |
| Repomix, gitingest | pack a repo into one prompt | the opposite: read *less*, only the delta |
| madge, dependency-cruiser | JS/TS dependency graphs | multi-language + events + agent workflow |
| Sourcegraph / SCIP | precise code intelligence | zero setup and zero dependencies, less precise |

## Contributing

Issues and PRs are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md). Run `python3 -m unittest discover -s tests -v`.
Related: [engineering-rules](https://github.com/mohamad-tn/engineering-rules), real PR gates for AI-written code.

MIT © Mohamad Tonbary
