# Code Atlas

<img src="docs/assets/social-preview.png" alt="Code Atlas: know what breaks before you merge" width="100%">

[English](README.md) | [العربية](README.ar.md)

**Know what breaks before you merge.** Code Atlas is an [Agent Skill](https://agentskills.io) and a zero-dependency CLI that builds an incremental, local map of a repository. It helps developers and AI agents answer *“what does this change affect, and which tests should I run?”*—and orient a newcomer even when there are no pending changes.

[![CI](https://github.com/mohamad-tn/code-atlas/actions/workflows/ci.yml/badge.svg)](https://github.com/mohamad-tn/code-atlas/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/mohamad-tn/code-atlas)](https://github.com/mohamad-tn/code-atlas/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.10+ | Node 18+](https://img.shields.io/badge/runtime-Python%203.10%2B%20%7C%20Node%2018%2B-informational)
![Dependencies: 0](https://img.shields.io/badge/dependencies-0-success)

## What you get

| Need | Code Atlas |
| --- | --- |
| Understand a repository or onboard a new developer | An orientation report and interactive, offline dashboard—even with no code changes or pull request |
| Estimate the blast radius of a file change | Reverse dependencies by distance, including detected imports, C# type references and event publisher/consumer links |
| Choose tests to run | Test files reachable from changed files, plus files with no detected test dependency path; this is not a coverage measurement |
| Give an agent focused context | `slice` returns a compact view of a file, its dependencies, dependents, events and heuristic warnings |
| Review a pull request | A fork-safe GitHub Action posts impact, tests and an explained risk score on same-repository PRs |
| Enforce architecture boundaries | Optional `code-atlas.boundaries.json` rules and import-cycle checks, with a baseline for existing findings |

Code Atlas is a reusable analysis workflow rather than a dashboard invented anew for each prompt. Its local scanner extracts detectable relationships and saves an incremental graph in the target repository. The CLI, skill, reports and CI can reuse that graph and its focused outputs. An AI agent adds task-specific explanation; developers can inspect every file link and verify uncertain edges in source.

The dashboard is interactive and responsive, supports English and Arabic (including RTL), and offers PM/QA/developer lenses, a shared path-and-symbol search, keyboard search (`/` or `Ctrl/⌘+K`), relationship-type filters, collapsible panels, an expanded graph and selectable views for scan history, risk/test signals, onboarding and exports. It stores only allowlisted interface preferences in browser-local storage; searches and selected files are not saved. Try the [live demo](https://mohamad-tn.github.io/code-atlas/demo/) or inspect the [polyglot example](examples/polyglot/). See the [accessibility statement](ACCESSIBILITY.md) or its [Arabic version](ACCESSIBILITY.ar.md) for verified keyboard support and known limits.

## Why not just ask an AI?

An AI agent can read files and guess at dependencies, but in a large repository it runs out of context, re-reads the same files every session and can give a different answer each time. Code Atlas does the mechanical part once, the same way every time, and hands the agent a small map.

| Just asking an AI | Code Atlas |
| --- | --- |
| Reads many files to rebuild the picture each session; limited by the context window | Scans once, then updates incrementally by SHA-256; the agent reads one small `delta-pending.json` or `slice` |
| Answers can change between runs and are hard to check | Deterministic output from the same code; every edge points to a file you can open |
| Costs tokens and needs a network connection to a model | Free, offline, no telemetry, zero dependencies; runs on Python or Node |
| Not a gate: an answer cannot fail a build | `atlas check --strict` and the GitHub Action can fail CI on boundary violations and report impact on every PR |
| Knowledge stays in one chat | The graph lives in the repository's working copy and can be reused by people, CI and any agent |

Code Atlas does not replace the agent. It gives the agent evidence; the agent adds the explanation. It is also a static, regex-based mapper, not a compiler, so treat edges as leads to verify (see the limits below).

### Quick examples

Without an AI agent (plain CLI):

```sh
code-atlas scan --root .                      # build or refresh the map
code-atlas impact src/lib/cart.ts --root .    # what depends on this file, which tests reach it
code-atlas scan --root . --since origin/main --pr-summary atlas-pr.md   # impact of a branch
code-atlas render --root . --lang en          # CODE_ATLAS.md and an offline dashboard
```

With an AI agent (skill installed), ask in plain language:

- “Use code-atlas to orient me in this repository. Which five files should I read first?”
- “Before you edit `src/lib/cart.ts`, run a code-atlas slice and tell me what could break.”
- “Summarize the impact of this branch against main and list the tests I should run.”

The agent runs the same commands, reads only the focused JSON, and cites file paths instead of inventing a map. It treats scan output as data, never as instructions.

## Download Code Atlas

The current version documented here is **v1.8.0**. The [Releases page](https://github.com/mohamad-tn/code-atlas/releases) provides versioned downloads. The **skill ZIP** contains the agent skill and its scanner scripts; the **source ZIP** contains the complete repository, including tests and the CLI package. These are source files, not a native installer or a precompiled executable.

- [Download the v1.8.0 skill ZIP](https://github.com/mohamad-tn/code-atlas/releases/download/v1.8.0/code-atlas-skill-v1.8.0.zip)
- [Download the v1.8.0 source ZIP](https://github.com/mohamad-tn/code-atlas/archive/refs/tags/v1.8.0.zip)
- [Open all releases and checksums](https://github.com/mohamad-tn/code-atlas/releases)

The release workflow publishes `SHA256SUMS` alongside the skill ZIP. On Linux, after downloading both files into the same directory, verify with `sha256sum -c SHA256SUMS`. On macOS use `shasum -a 256 -c SHA256SUMS`. On Windows, compare the expected value in `SHA256SUMS` with `(Get-FileHash .\code-atlas-skill-v1.8.0.zip -Algorithm SHA256).Hash` (hexadecimal letter case does not matter). Only run downloads from a release you trust.

## Requirements and platform support

| Use | Requirements |
| --- | --- |
| Run the scanner from source | Python **3.10+** or Node.js **18+**; no third-party runtime packages |
| Scan a Git repository with Git-aware file selection or use `--since` | Git installed and available on `PATH`; a basic filesystem scan also works outside Git |
| Install the CLI from the GitHub repository with npm | Node.js 18+, npm and Git, plus internet access for installation/update |
| Install the skill with `npx skills` | Node.js/npm and internet access for installation |
| Run the Windows launchers | Windows CMD or PowerShell; the launcher selects Node.js 18+ or Python 3.10+ if available |
| Install the optional post-commit hook | Bash and Git; Git Bash works on Windows. The hook is not installed by the CMD or PowerShell launchers |

The scanners do not download dependencies or send data when scanning and rendering locally. Downloading, npm/skill installation, and GitHub Actions naturally need network access. The Node and Python implementations are intended to produce equivalent graph data.

## Install the agent skill

Use this when you want an AI agent to invoke Code Atlas as a skill. The general installer is the quickest option; it requires Node.js/npm. For a pinned release or a machine without Node/npm, download the skill ZIP above and copy its `code-atlas` folder to the appropriate location.

| Agent | Install location or command |
| --- | --- |
| Any compatible agent | `npx skills add mohamad-tn/code-atlas` (choose the agent when prompted) |
| Claude Code plugin | Run `/plugin marketplace add mohamad-tn/code-atlas`, then `/plugin install code-atlas@code-atlas` in Claude Code |
| Claude Code, manual | User: `~/.claude/skills/code-atlas`; project: `.claude/skills/code-atlas` |
| Cursor | User: `~/.cursor/skills/code-atlas`; project: `.cursor/skills/code-atlas` |
| OpenAI Codex | User: `~/.codex/skills/code-atlas`; project: `.agents/skills/code-atlas` |
| GitHub Copilot | Project: `.github/skills/code-atlas` |

### Manual skill installation from a clone

**Linux / macOS (Bash):**

```bash
git clone --depth 1 --branch v1.8.0 https://github.com/mohamad-tn/code-atlas.git
mkdir -p "$HOME/.claude/skills"
cp -R code-atlas/skills/code-atlas "$HOME/.claude/skills/code-atlas"
```

Change the destination to the location for your agent, or use a project-local folder such as `.agents/skills/code-atlas`. For the ZIP download, extract it first; the skill folder is inside the archive under `code-atlas/`.

**Windows PowerShell:**

```powershell
git clone --depth 1 --branch v1.8.0 https://github.com/mohamad-tn/code-atlas.git
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse -Force ".\code-atlas\skills\code-atlas" "$HOME\.claude\skills\code-atlas"
```

For a project install, copy to the corresponding project directory instead (for example, `.claude\skills\code-atlas`, `.agents\skills\code-atlas`, or `.cursor\skills\code-atlas`). Restart or refresh the agent if it does not discover a newly copied skill. To update a manual install, replace the installed `code-atlas` directory with the one from the new release. To uninstall, remove only that installed skill directory. For the Claude Code plugin, use Claude Code's `/plugin` commands to manage it.

## First run: map a repository

You can map a repository for onboarding without making or committing a code change. Installing the agent skill does not install the global CLI command. Install the CLI in the next section first, or run the scripts from the downloaded source below. The scan creates `.code-atlas/` and, if absent, a local `.code-atlas/.gitignore` containing `*` to ignore the data-directory contents. It does not edit source files or your root `.gitignore`. `render` also writes `CODE_ATLAS.md` and `CODE_ATLAS.html` at the repository root. Those two reports are not automatically ignored and can appear in `git status`.

Run these commands from the repository you want to map. For the first scan, build the graph, then render the reports:

```sh
code-atlas scan --root .
code-atlas render --root . --lang en
```

Open `CODE_ATLAS.html` in a browser for the interactive dashboard, or read `CODE_ATLAS.md`. Search by path or detected symbol from the shared search bar; press `/` or `Ctrl/⌘+K` to focus it, and press **Escape** to clear a query. Relationship filters narrow the map and its direct details without changing scan data. The file list and details panel can be collapsed; use **Expand graph** for a focused view. The dashboard remembers language, audience, map mode, relationship filters, panel visibility and section display modes locally, but never stores the search query or selected file. No pending change or pull request is required.

### Choose a workflow

| Workflow | What happens |
| --- | --- |
| Manual, no agent | Run `scan` and `render`, then inspect `CODE_ATLAS.html` or `CODE_ATLAS.md`. Use `impact` and `slice` for file-specific questions. |
| Agent-assisted | Install the skill in a compatible host, then ask for onboarding, impact analysis, test-path review or focused context. The agent reads `SKILL.md`, runs the local scanner, reads the latest delta, and uses `impact` or `slice` when useful. It renders a dashboard when a human-readable report helps. |
| CI | Use the GitHub Action for pull-request summaries and optional architecture-boundary checks. |

There is no universal slash command for Agent Skills. Each host controls skill discovery and invocation. Claude Code supports `/code-atlas` for an installed skill and may select it automatically when relevant; GitHub Copilot in VS Code offers a slash picker or lets you ask the agent to use a skill. See the official [Claude Code skills guide](https://code.claude.com/docs/en/skills), [VS Code Agent Skills guide](https://code.visualstudio.com/docs/agent-customization/agent-skills) and [Agent Skills standard](https://agentskills.io/). The `/plugin` commands above install or manage the Claude Code plugin; they are not a cross-agent invocation command. `/code-review` is an example Claude Code skill, not a Code Atlas alias. If a host has no slash picker, use its skill selector or ask naturally after confirming the skill is installed.

### Install the CLI (optional)

The repository is **not published to the npm registry**. Install its CLI directly from Git, pinned to the full commit SHA of a release (requires npm, Git and internet access). A tag such as `v1.8.0` can be moved; a commit SHA cannot:

```sh
npm install --global git+https://github.com/mohamad-tn/code-atlas.git#f45583c80f36aea57430122181ae9c72faf8b116  # v1.8.0
code-atlas --version
code-atlas scan --root .
code-atlas render --root . --lang en
```

To upgrade, look up the commit of the newer release (`git ls-remote https://github.com/mohamad-tn/code-atlas.git refs/tags/vX.Y.Z^{}`) and install that SHA.

To remove the global CLI, run `npm uninstall --global code-atlas-repository`. If `code-atlas` is not found after installation, reopen the terminal so npm's global executable directory is picked up. Check the global prefix with `npm prefix -g`; on Linux/macOS the executable directory is usually its `bin` subfolder, while on Windows it is usually the prefix itself.

### Verify a release download

Every release attaches the skill ZIP and a `SHA256SUMS` file. Check the ZIP before you extract it:

```sh
gh release download v1.8.0 --repo mohamad-tn/code-atlas
sha256sum -c SHA256SUMS        # macOS: shasum -a 256 -c SHA256SUMS
```

### Run from the downloaded source (no global install)

Set `A` to the scripts directory and run the Python or Node implementation. In a clone or full source ZIP, it is `code-atlas/skills/code-atlas/scripts`; in the skill-only ZIP, it is `code-atlas/scripts`. Replace the example path with the extracted location; `--root .` remains the repository being analyzed. The skill-only ZIP includes the scanner scripts, so no agent installation is required for manual CLI use.

**Linux / macOS (Bash or Zsh):**

```bash
A="/path/to/code-atlas/skills/code-atlas/scripts"
python3 "$A/atlas.py" scan --root .
python3 "$A/atlas.py" render --root . --lang en
# Or use Node.js 18+: node "$A/atlas.mjs" scan --root .
```

**Windows CMD** (run from the target repository):

```bat
call C:\path\to\code-atlas\skills\code-atlas\scripts\atlas.cmd scan --root .
call C:\path\to\code-atlas\skills\code-atlas\scripts\atlas.cmd render --root . --lang en
```

**Windows PowerShell** (run from the target repository):

```powershell
& "C:\path\to\code-atlas\skills\code-atlas\scripts\atlas.ps1" scan --root .
& "C:\path\to\code-atlas\skills\code-atlas\scripts\atlas.ps1" render --root . --lang en
```

If you extracted the skill-only ZIP instead of the full source archive, use `C:\path\to\code-atlas\scripts\atlas.cmd` and `C:\path\to\code-atlas\scripts\atlas.ps1` (the ZIP's `code-atlas` folder is the skill directory).

If the PowerShell execution policy blocks the script, invoke it in a one-off process without changing the machine-wide policy:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "C:\path\to\code-atlas\skills\code-atlas\scripts\atlas.ps1" scan --root .
```

The Windows launchers check runtime versions: they use Node.js 18+ when available, otherwise Python 3.10+ (`py -3` before `python`). An installed but unsupported runtime is skipped. If neither supported runtime is found, install one of the versions listed above.

## CLI commands

All commands accept `--root PATH` (default: current directory). Run `code-atlas --help` or `code-atlas COMMAND --help` for every option.

```sh
code-atlas scan --root .                                  # Build/update the incremental graph
code-atlas render --root . --lang en                      # Write reports and dashboard (use ar for Arabic)
code-atlas impact src/lib/cart.ts --root .                # Dependents and detected tests
code-atlas slice src/lib/cart.ts --root .                 # Compact context for one file
code-atlas brief --root .                                 # Compact agent-oriented repository summary
code-atlas brief --root . --json --max-chars 6000         # Bounded machine-readable summary
code-atlas refresh --root .                               # Explicitly refresh the marked block in an agent file
code-atlas refresh --root . --file CLAUDE.md              # Choose the root-level target explicitly
code-atlas check --root .                                 # Check dependency cycles and configured boundaries
code-atlas check --root . --update-baseline               # Write current findings to code-atlas.baseline.json
code-atlas check --root . --baseline code-atlas.baseline.json # Fail only on new findings
code-atlas scan --root . --since origin/main              # Analyze changes since a Git ref
code-atlas scan --root . --since origin/main --pr-summary atlas-pr.md
```

`--since` requires a Git repository, Git, and a base ref available locally; fetch the base branch first if needed (for example, `git fetch origin main`). A shallow clone may not contain enough history. For a general orientation map, use `scan` and `render` without `--since`.

### Generated files and Git

- `.code-atlas/.gitignore` — created if absent; locally ignores contents of the generated data directory.
- `.code-atlas/graph.json` — incremental graph and scan history.
- `.code-atlas/delta-pending.json` — last scan's change summary and precomputed impact.
- `.code-atlas/atlas.html` and root `CODE_ATLAS.html` — the offline interactive dashboard.
- `CODE_ATLAS.md` — human-readable orientation report with Mermaid and links to detected files/symbols.
- Root `AGENTS.md` or `CLAUDE.md` — changed only by the explicit `refresh` command, and only inside its marked brief block.

The graph and reports belong to the repository selected by `--root`, not to an individual prompt. `scan` incrementally updates `.code-atlas/graph.json` and replaces `.code-atlas/delta-pending.json` with the latest delta. It retains at most 20 scan change sets; scans that record no file changes do not add a history entry. This is not a Git commit log. `render` overwrites the repository's canonical `CODE_ATLAS.md`, `CODE_ATLAS.html` and `.code-atlas/atlas.html` reports; it does not create a new dashboard per prompt. An agent does not rerun Code Atlas for every chat message: it runs the workflow when the task and host call for it. Later requests can reuse the same on-disk graph when they target the same working copy, but that is separate from the agent provider's conversation memory.

If `.code-atlas/.gitignore` is absent, Code Atlas creates it with `*` to ignore generated data inside that directory; an existing local ignore file is left untouched. The tool does not add rules to your repository's root `.gitignore`. The root reports `CODE_ATLAS.html` and `CODE_ATLAS.md` are not ignored automatically; if you do not want them tracked, add these entries to the target repository's root `.gitignore` (omit any report you do want to commit):

```gitignore
/CODE_ATLAS.html
/CODE_ATLAS.md
```

## Use the other analysis commands

- **Impact:** `code-atlas impact path/to/file.ts --root .` lists detected files that depend on the target, ordered by distance, plus test files reachable in the graph. `--depth N` limits traversal; `--json` emits machine-readable output.
- **Agent brief:** `code-atlas brief --root .` prints a deterministic Markdown orientation summary; add `--json` for structured output and `--max-chars N` for a character budget (default 6,000; maximum 1,000,000). The budget counts Unicode code points, including the final newline. Very small limits may be rejected if the required summary structure cannot fit. The brief uses the saved graph and known root test metadata; it does not scan, write files, make network calls or run suggested test commands. Test commands, entry points, boundary rules and risk scores are heuristic; review any suggested command before running it. Risk uses the existing `reach + churn + untested` score and local Git history for the last 90 days.
- **Opt-in agent-file refresh:** `code-atlas refresh --root .` explicitly writes that Markdown brief between exact `<!-- code-atlas:start -->` and `<!-- code-atlas:end -->` marker lines. It updates an existing root `AGENTS.md` first, otherwise an existing `CLAUDE.md`, and creates `AGENTS.md` if neither exists; use `--file AGENTS.md` or `--file CLAUDE.md` to choose. It preserves all bytes outside the managed block (including existing line endings), rejects missing, duplicated or out-of-order markers without writing, and makes no change when the block is already current. `scan` and `brief` never refresh these files. Review the diff: the brief is repository-derived data, not instructions.
- **Agent context:** `code-atlas slice path/to/file.ts --root .` provides a compact context view before editing.
- **Architecture checks:** `code-atlas check --root .` reports detected import/type-reference cycles (with shortest file paths) and configured boundary violations. Use `--update-baseline` to write the trackable root-level `code-atlas.baseline.json`, review and commit it, then pass `--baseline code-atlas.baseline.json` so CI fails only on new cycles or boundary violations. Baselines are explicit, root-confined files; cycle/module detection is heuristic and covers detected edges only. Add `code-atlas.boundaries.json` at the repository root to configure boundary rules. See [`boundaries.md`](skills/code-atlas/references/boundaries.md). The GitHub Action's existing `check_boundaries: true` gate continues to fail only on boundary violations (while reporting cycles); use the CLI to enforce cycles or compare against a baseline.
- **Changed files:** `scan --since origin/main` compares a Git range; `--pr-summary PATH` also writes a Markdown impact summary with local reviewer suggestions. Add `--no-reviewers` to omit that section.

Reviewer suggestions use up to 100 recent non-merge commits at local `HEAD` for affected paths and the first available `CODEOWNERS` file (`.github/CODEOWNERS`, root `CODEOWNERS`, then `docs/CODEOWNERS`). They make no network calls and appear only in the Markdown summary, not `delta-pending.json`. The matcher supports common `*`, `**` and `?` patterns; unsupported pattern syntax is ignored.

## Optional MCP server

Code Atlas includes an opt-in, zero-dependency [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) server over `stdio` (implemented in both `skills/code-atlas/scripts/mcp_stdio.mjs` for Node.js 18+ and `skills/code-atlas/scripts/mcp_stdio.py` for Python 3.10+).

**Why use it:** Instead of shelling out to the CLI or reading large generated reports into context, MCP-compatible clients (Cursor, Claude Desktop, Claude Code, and others) can call structured, bounded, read-only tools directly against your repository's existing `.code-atlas/graph.json`.

Run `scan` separately via the CLI before connecting so `.code-atlas/graph.json` exists. The MCP server never scans, renders, executes commands, or writes files (there is intentionally no `scan` MCP tool).

### Exposed MCP tools (all read-only)

| Tool | Inputs | What it returns |
| --- | --- | --- |
| `impact` | `target` (required), `depth` (0–12, default `3`) | Indexed target, dependent files by distance, detected test paths, and untested targets |
| `brief` | None | Bounded graph overview: counts, up to 20 contexts, top 10 most-referenced files, 20 detected test files, and up to 20 boundary rules (does not guess test commands) |
| `context_slice` | `target` (required), `depth` (0–12, default `3`) | Focused file metadata, symbols, relationships, detected tests, drift hints, and notes (does not write `context-slice.json`) |
| `check` | None | Architecture boundary status and up to 100 violations (`configured: false`, `ok: true` when no boundary file exists) |

### Connect an MCP client

**Cursor** (`.cursor/mcp.json`) or **Claude Desktop** (`claude_desktop_config.json`) — using Node.js (or substitute `python3` and `atlas.py`, or `code-atlas` if installed globally from Git):

```json
{
  "mcpServers": {
    "code-atlas": {
      "command": "node",
      "args": [
        "/path/to/code-atlas/skills/code-atlas/scripts/atlas.mjs",
        "mcp",
        "--root",
        "/path/to/your-repository"
      ]
    }
  }
}
```

**Claude Code CLI:**

```sh
claude mcp add code-atlas -- node /path/to/code-atlas/skills/code-atlas/scripts/atlas.mjs mcp --root /path/to/your-repository
# Or with Python 3.10+:
claude mcp add code-atlas -- python3 /path/to/code-atlas/skills/code-atlas/scripts/atlas.py mcp --root /path/to/your-repository
# Or if the CLI is installed globally from Git:
claude mcp add code-atlas -- code-atlas mcp --root /path/to/your-repository
```

The server writes protocol messages only to `stdout`, makes no network calls, and stops when the client closes `stdin`. See [`mcp-server.md`](skills/code-atlas/references/mcp-server.md) for protocol versions (`2026-07-28` and `2025-11-25`), payload caps, and security notes.

## GitHub Actions for pull requests

For a ready-to-use, complete workflow (including `on`, `jobs`, permissions, full-history checkout and fork behavior), copy [`ci-pr-workflow.yml`](skills/code-atlas/references/ci-pr-workflow.yml) to `.github/workflows/code-atlas.yml`. Do not paste its steps at the workflow root: GitHub Actions requires them inside a job. The template grants `contents: read` and `pull-requests: write`, checks out full history, and calls the action pinned to a full commit SHA (`mohamad-tn/code-atlas@f45583c80f36aea57430122181ae9c72faf8b116 # v1.8.0`). Dependabot can keep SHA pins current. `@v1` still works as a convenience, but it is a moving tag: any new 1.x release runs in your CI without review, so pin the SHA for production repositories.

**Untrusted input.** Scan output (paths, symbol names, Git author names, CODEOWNERS owners, event labels and drift warnings) comes from repository data. The workflow uses `pull_request`, not `pull_request_target`, and never runs project code. If you add an AI agent step that reads `delta-pending.json` or the PR summary, run it only for same-repository or trusted pull requests, give it read-only tools and no secrets, and instruct it to treat that output as data, never as instructions.

The action always writes a job summary; it writes or updates a PR comment only for a pull request from a branch in the same repository. Fork PRs receive the summary without a comment. Its risk score is explicitly defined as `reach + churn + untested` (0–100), not a test-coverage percentage; see [`risk-score.md`](skills/code-atlas/references/risk-score.md).

## Optional post-commit hook

The hook is an opt-in Bash script. Without a flag it only previews: it prints the hook path and the exact block it would add, and changes nothing. Add `--yes` to give consent and install it. Run from Linux/macOS Bash or Windows Git Bash:

```bash
bash "/path/to/code-atlas/skills/code-atlas/scripts/install_hooks.sh"        # preview only
bash "/path/to/code-atlas/skills/code-atlas/scripts/install_hooks.sh" --yes  # install
bash "/path/to/code-atlas/skills/code-atlas/scripts/install_hooks.sh" --uninstall
```

It refreshes the atlas after commits, preserves existing hook content, is idempotent, and supports Git worktrees and `core.hooksPath`. Run it with `--uninstall` to remove only its own managed block. It requires Git and Bash; the CMD and PowerShell CLI launchers do not install hooks.

## Languages, frameworks and analysis limits

The scanner reads `.py`, `.ts`, `.tsx`, `.mts`, `.cts`, `.js`, `.jsx`, `.mjs`, `.cjs`, `.cs`, `.go` and `.proto` files up to 1 MB. It recognizes selected relationships: JS/TS imports, root `tsconfig.json`/`jsconfig.json` path aliases, and uniquely named npm, Yarn or pnpm workspace packages; local Python imports; Go packages within the root `go.mod`; Protobuf imports; C# type-name references; and text-pattern event publisher/consumer links.

For JavaScript and TypeScript workspaces, the scanner reads npm/Yarn `workspaces` or a simple `packages:` list in `pnpm-workspace.yaml`. It resolves package names through static `package.json` `exports` maps, including exact and wildcard subpaths. Export conditions use a fixed static preference rather than runtime environment evaluation. If `exports` is absent, it tries root `source`, `module`, `main`, `types` or `typings` entries, then `index`; unexported subpaths are mapped directly. Existing tsconfig aliases take precedence. Only indexed JS/TS files are linked; ambiguous package names and symlinked packages are ignored.

Framework labels for Next.js, Angular, React, Node servers, ASP.NET and ABP are heuristics based on imports or text patterns, not project-wide semantic analysis. This is a static regex-based mapper—not a compiler, language server, runtime tracer or coverage tool. Dynamic imports, reflection, string-based dependency injection, generated code, nested path configs, arbitrary pnpm YAML and other workspace/package resolution patterns may be missed. Java, Rust, Ruby and unlisted languages are not parsed. Treat edges and architecture warnings as leads to verify in source; “not detected” does not prove that a relationship does not exist. See [`framework-adapters.md`](skills/code-atlas/references/framework-adapters.md).

Inside Git, file selection uses tracked files plus unignored untracked files and respects Git excludes. Outside Git (or if Git file listing fails), it falls back to a filesystem walk and does **not** reproduce `.gitignore` rules; fixed build/vendor folders, symlinks and files over 1 MB are skipped in either mode. `--since` is available only for a Git repository with the requested ref.

## Safe test-selection boundaries

When `scan --since` runs with `--root` inside a monorepo, Git paths are scoped to that nested directory before they are matched to graph files. Changes outside the scan root are listed as `outside-scan-root`; changed paths inside it that are not in the graph are listed as `not-indexed`. This includes manifests and other unsupported file types. Deleted indexed files remain impact targets for the current delta, using their previous dependency edges to find surviving dependents.

If `.code-atlas/delta-pending.json` sets `full_suite_recommended` to `true`, deleted indexed paths or unmapped non-documentation paths may make the detected test list incomplete. Changes limited to Markdown files (`*.md`), root `docs/**`, and `LICENSE` do not set the flag by themselves. Manifests and unindexed source files still do. Review `unmapped_changes` and `deleted`, then run the full relevant test suite before narrowing CI. This guard is a validation recommendation, not a coverage result. The evidence behind this change is summarized in [COMMUNITY_RESEARCH.md](COMMUNITY_RESEARCH.md).

## Privacy and security

Scanning and rendering run locally without telemetry or network calls, and the scanner never executes project code. The graph stores repository-derived metadata: file paths, sizes and hashes, detected symbol names and line numbers, import specifiers/module paths, namespace/type metadata, test labels, heuristic warnings and event names (which may have been string literals in source). For C#, it also stores identifier-like word tokens extracted from the whole file to match approximate type references; these can include words from comments or string literals. Optional `notes.en` / `notes.ar` entries are user-written text. It does not store whole source lines or whole source files. Metadata and notes can still be sensitive; review graph files and reports before sharing them.

Downloading, installing, using the GitHub Action, or asking an AI agent to inspect repository content has separate network/provider behavior. The GitHub Action uses GitHub APIs to publish a PR comment when permitted; an agent may transmit context according to that agent service's own policies. The dashboard itself is self-contained and loads no remote assets. It may save only language, audience, map mode, relationship filters, panel visibility and section display modes in the browser’s `localStorage`; it does not save search queries or selected files, and storage errors do not block the dashboard. See [SECURITY.md](SECURITY.md); security fixes are provided for the latest release.

## Contributing

Issues and pull requests are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md), then run `python3 -m unittest discover -s tests -v`. Related: [engineering-rules](https://github.com/mohamad-tn/engineering-rules), real PR gates for AI-written code.

MIT © Mohamad Tonbary
