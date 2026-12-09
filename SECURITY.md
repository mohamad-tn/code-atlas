# Security policy

## Reporting a vulnerability

Report security problems privately with GitHub's **Report a vulnerability** button (Security tab → Advisories).
Please do not open a public issue. Include what you found, how to reproduce it, and the affected file.
You will get an acknowledgement, and we will agree a fix and a disclosure date with you.

## Supported versions

The latest release receives fixes.

## Threat model

Code Atlas reads a repository and writes files under `.code-atlas/` (including a local `.gitignore`) and, when you run `render`, root-level `CODE_ATLAS.md` and `CODE_ATLAS.html`.

- **Local scanner: no network, no telemetry, no code execution.** The scanner never runs project code. The GitHub Action may call GitHub APIs to publish an authorized pull-request comment; that is separate from local scanning.
- **No complete source files or lines in outputs.** The graph does contain repository-derived metadata: paths, sizes and hashes, symbol names and line numbers, import specifiers, namespace/type labels, test labels, heuristic warnings and event names (some of which may originate in source string literals). For C#, it also stores identifier-like word tokens from the whole file for approximate type-reference matching; these may include words from comments or string literals. Optional `notes.en` / `notes.ar` fields contain user-written text. Treat metadata and notes as potentially sensitive. Leaking complete source lines or files into the graph is a vulnerability.
- **Stay inside the root.** Symlinks are not followed and paths are repo-relative. Reading outside the root is a vulnerability.
- **Dashboard.** Data is embedded as escaped JSON, rendered with `textContent`, under a CSP that blocks all remote loads. Any script injection through file names or notes is a vulnerability.
- **Hooks** are opt-in, never replace existing hook content and never fail a commit.
- **CI template** uses `pull_request` (not `pull_request_target`), read-only checkout credentials, pinned actions, and comments only on same-repo PRs.

Out of scope: running the scanner on a repository you do not trust and then opening its `CODE_ATLAS.md` in a Markdown renderer that executes HTML.
