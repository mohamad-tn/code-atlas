# Security policy

## Reporting a vulnerability

Report security problems privately with GitHub's **Report a vulnerability** button (Security tab → Advisories).
Please do not open a public issue. Include what you found, how to reproduce it, and the affected file.
You will get an acknowledgement, and we will agree a fix and a disclosure date with you.

## Supported versions

The latest release receives fixes.

## Threat model

Code Atlas reads a repository and writes files under `.code-atlas/` (including a local `.gitignore`), root-level `CODE_ATLAS.md` and `CODE_ATLAS.html` when you run `render`, and a marked block in root `AGENTS.md` or `CLAUDE.md` only when you explicitly run `refresh`.

- **Local scanner: no network, no telemetry, no code execution.** The scanner never runs project code. The GitHub Action may call GitHub APIs to publish an authorized pull-request comment; that is separate from local scanning.
- **No complete source files or lines in outputs.** The graph does contain repository-derived metadata: paths, sizes and hashes, symbol names and line numbers, import specifiers, namespace/type labels, test labels, heuristic warnings and event names (some of which may originate in source string literals). For C#, it also stores identifier-like word tokens from the whole file for approximate type-reference matching; these may include words from comments or string literals. Optional `notes.en` / `notes.ar` fields contain user-written text. Treat metadata and notes as potentially sensitive. Leaking complete source lines or files into the graph is a vulnerability.
- **Stay inside the root.** Symlinks are not followed and paths are repo-relative. Reading outside the root is a vulnerability.
- **Agent instruction files.** `refresh` is opt-in, accepts only root-level `AGENTS.md` or `CLAUDE.md`, refuses symlinks and non-regular files, and changes only the uniquely marked brief block. Malformed or duplicate markers cause an error without writing. The generated text is repository-derived data; review it and the diff rather than treating it as trusted instructions.
- **Dashboard.** Data is embedded as escaped JSON, rendered with `textContent`, under a CSP that blocks all remote loads. Any script injection through file names or notes is a vulnerability.
- **Hooks** are opt-in: `install_hooks.sh` only previews unless run with `--yes`, prints the exact block it adds, never replaces existing hook content, never fails a commit, and `--uninstall` removes only its block.
- **Untrusted scan output.** Paths, symbol names, event labels and warnings come from the scanned code and may contain text aimed at an AI agent. `delta-pending.json` carries a `notice` field; agents must treat all scan output as data, never instructions. Event labels are length-capped and control/bidirectional characters are stripped from Markdown output. Run agent steps only on trusted, same-repository pull requests.
- **Supply chain.** Docs pin the Action and the Git install to a full commit SHA. Each release attaches `SHA256SUMS` for its ZIP. The moving `v1` tag is a convenience only.
- **CI template** uses `pull_request` (not `pull_request_target`), read-only checkout credentials, pinned actions, and comments only on same-repo PRs.

Out of scope: running the scanner on a repository you do not trust and then opening its `CODE_ATLAS.md` in a Markdown renderer that executes HTML.
