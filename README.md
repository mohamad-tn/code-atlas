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
$ python3 skills/code-atlas/scripts/atlas.py scan
[code-atlas] files=262 edges=233 reparsed=3 added=0 modified=3 deleted=0

$ python3 skills/code-atlas/scripts/atlas.py impact format.ts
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

The scanner reads `.py`, `.ts`, `.tsx`, `.mts`, `.cts`, `.js`, `.jsx`, `.mjs`, `.cjs`, `.cs`, `.go` and `.proto` files.
Framework labels for Next.js, Angular, React, Node servers, ASP.NET and ABP are inferred from imports or text patterns;
they are not project-wide semantic analysis. See the exact resolver rules and limitations in
[`framework-adapters.md`](skills/code-atlas/references/framework-adapters.md).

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

To map a repository for onboarding, run a scan and render even when no files changed. Then ask the agent to explain
its contexts, hotspots, and detected file relationships. The map is a starting point for exploration; it does not
require a PR or a pending change.

Then ask your agent: *"What breaks if I change `OrderAppService`?"*, *"Summarize what this session changed and what QA should test"*,
or *"حدّث أطلس الكود واعرض نطاق تأثير آخر تعديل"*.

## Use without an agent

Install Node.js 18+ or Python 3.10+. The scanners have no third-party dependencies. From a release tag, npm can
install the CLI directly from GitHub; this repository is not published to the npm registry:

```sh
npm install --global git+https://github.com/mohamad-tn/code-atlas.git#v1.4.0
code-atlas scan --root .
code-atlas render --root .
```

Or run the scripts from a clone:

```sh
A=skills/code-atlas/scripts
python3 "$A/atlas.py" scan --root .       # or: node "$A/atlas.mjs" scan --root .
python3 "$A/atlas.py" impact src/lib/cart.ts --root .
python3 "$A/atlas.py" slice src/lib/cart.ts --root .
python3 "$A/atlas.py" render --root . --lang en
python3 "$A/atlas.py" check --root .
python3 "$A/atlas.py" scan --root . --since origin/main --pr-summary atlas-pr.md
```

On Windows CMD, run `skills\code-atlas\scripts\atlas.cmd scan --root .`. In PowerShell, run
`& .\skills\code-atlas\scripts\atlas.ps1 scan --root .`. Both wrappers prefer Node.js, then fall back to Python.
Rendering writes `CODE_ATLAS.md`, the easy-to-open `CODE_ATLAS.html`, and `.code-atlas/atlas.html`.

The same scan and render commands work for general repository exploration when nothing changed. `impact` is for a
specific file; `scan --since` is for a Git change range. The generated map links detected source files and symbols.

The optional post-commit hook is a Bash script. Install it from Bash or Git Bash with `bash "$A/install_hooks.sh"`.
It refreshes the atlas after commits, preserves an existing hook, is idempotent, and supports worktrees and
`core.hooksPath`. Use `--uninstall` to remove only its own block. CMD and PowerShell launchers do not install hooks.

**GitHub Action (PR impact + risk):**

```yaml
# .github/workflows/code-atlas.yml
- uses: actions/checkout@v4
  with: { fetch-depth: 0 }
- uses: mohamad-tn/code-atlas@v1
  with:
    check_boundaries: true # optional; requires a boundaries JSON file
```

Writes a sticky PR comment with blast radius, tests to run, and a **documented risk score**
(`reach + churn + untested`, see [`risk-score.md`](skills/code-atlas/references/risk-score.md)).
Fork PRs get the job summary only (no comment write). Or copy
[`ci-pr-workflow.yml`](skills/code-atlas/references/ci-pr-workflow.yml).

## How it works

1. Use `git ls-files` to include tracked files and unignored untracked files (respecting Git excludes); outside a Git
   repository, fall back to a filesystem walk. Skip symlinks, vendored/build folders and files over 1 MB.
2. Hash each file; re-parse only new or changed ones with small, tested regex extractors.
3. Resolve imports to files and match event publishers to consumers; store the graph in `.code-atlas/graph.json`.
4. Write `delta-pending.json` (changed files + precomputed impact): the only thing the agent has to read.

Formats: [`output-schemas.md`](skills/code-atlas/references/output-schemas.md) · per-stack details:
[`framework-adapters.md`](skills/code-atlas/references/framework-adapters.md).

## Honest limits

- Static and regex-based, not a compiler: dynamic imports, DI by string, reflection and generated code are missed.
  Treat edges as strong hints. The agent is told to say "not detected" rather than guess.
- No coverage percentages: "tests to run" means test files that reach the change through the graph.
- Scanning is limited to the listed file extensions and files no larger than 1 MB. Java, Rust, Ruby and other
  unlisted languages are not parsed. Package-level workspace imports resolve only when a root `tsconfig.json` or
  `jsconfig.json` path alias maps them. Nested configs, package-manager workspaces and `package.json` exports are not resolved.
- Framework names are per-file heuristics. They are labels, not proof that the repository uses a framework or that a
  route, dependency-injection binding, runtime call, or test is understood.

## Privacy and security

Runs fully offline; no network calls, no telemetry. The graph stores file paths, symbol names and line numbers,
**never source lines or string literals**, so secrets in code do not reach the atlas. `.code-atlas/` ignores itself in
git by default. `CODE_ATLAS.html` is also ignored by default. The dashboard has a strict CSP, loads nothing remote
and renders all graph data as text. Generated reports contain repository paths and symbol names, so review them before sharing.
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
