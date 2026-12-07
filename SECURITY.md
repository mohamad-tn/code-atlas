# Security policy

## Reporting a vulnerability

Report security problems privately with GitHub's **Report a vulnerability** button (Security tab → Advisories).
Please do not open a public issue. Include what you found, how to reproduce it, and the affected file.
You will get an acknowledgement, and we will agree a fix and a disclosure date with you.

## Supported versions

The latest release receives fixes.

## Threat model

Code Atlas reads a repository and writes files under `.code-atlas/` (and `CODE_ATLAS.md` when you run `render`).

- **No network, no telemetry, no code execution.** The scanner never runs project code. A change that adds any of these is a vulnerability.
- **No source text in outputs.** Only paths, symbol names, line numbers, import specifiers and event names are stored. Leaking source lines or string literals into the graph is a vulnerability.
- **Stay inside the root.** Symlinks are not followed and paths are repo-relative. Reading outside the root is a vulnerability.
- **Dashboard.** Data is embedded as escaped JSON, rendered with `textContent`, under a CSP that blocks all remote loads. Any script injection through file names or notes is a vulnerability.
- **Hooks** are opt-in, never replace existing hook content and never fail a commit.
- **CI template** uses `pull_request` (not `pull_request_target`), read-only checkout credentials, pinned actions, and comments only on same-repo PRs.

Out of scope: running the scanner on a repository you do not trust and then opening its `CODE_ATLAS.md` in a Markdown renderer that executes HTML.
