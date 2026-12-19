# Roadmap

Status as of 19 Dec 2026. Latest release: **v1.8.0** (tag `f45583c`, CI and Release green). Moving tag `v1` points to the same commit.

## Package decision

Not published to a package registry yet, on purpose.

- **GitHub Packages (npm)** works with `GITHUB_TOKEN`, but it needs a scoped name (`@mohamad-tn/code-atlas`) and every user must configure registry auth even for public packages. That is worse than the current SHA-pinned Git install, so it is not recommended.
- **npm registry (recommended when ready):** publish `code-atlas` (or `@mohamad-tn/code-atlas`) with npm trusted publishing (OIDC from the Release workflow, `--provenance`). No long-lived secret is stored, but the owner must create the npm package and link this repository once on npmjs.com. Prepared on `main` (`package.json` renamed to `code-atlas` with `publishConfig`, and `.github/workflows/release.yml` updated with `id-token: write` and an OIDC `publish-npm` job); waiting for the initial package publication and trusted-publisher link on npmjs.com.
- **PyPI** would need packaging work (a module layout and entry point); lower value because Node and Python CLIs are at parity and Node is already the global CLI.

## Community pain points and roadmap

Research, Dec 2026. Qualitative signals, not prevalence data. See also [`COMMUNITY_RESEARCH.md`](COMMUNITY_RESEARCH.md).

| Pain point | Sources | Code Atlas today (v1.8.0) | Next step |
| --- | --- | --- | --- |
| Agents lose context after compaction and re-read the repo, burning tokens | [HN 47260775](https://news.ycombinator.com/item?id=47260775), [r/ClaudeCode](https://www.reddit.com/r/ClaudeCode/comments/1xbq4wv/how_do_developers_using_ai_coding_agents_manage/), [r/ContextEngineering](https://www.reddit.com/r/ContextEngineering/comments/1utge2u/why_ai_tools_fail_on_large_repos_the_stateless/) | Token-budgeted `brief` command, per-file `slice`, `delta-pending.json`, and opt-in read-only stdio MCP server (`impact`, `brief`, `context_slice`, `check`) | Optional watch mode or editor integrations if demand warrants |
| Hand-written CLAUDE.md or architecture docs go stale | [HN 47260775](https://news.ycombinator.com/item?id=47260775), [HN 47502032](https://news.ycombinator.com/item?id=47502032) | `render`, opt-in marked block refresh for `AGENTS.md`/`CLAUDE.md`, and opt-in post-commit hook | Keep generated blocks concise as repo topologies grow |
| Architecture drift from AI suggestions | [r/AI_Agents](https://www.reddit.com/r/AI_Agents/comments/1rbqojq/how_are_you_managing_architectural_drift_from_ai/), [ArchUnit](https://www.archunit.net/blog/fitness-functions-for-ai-generated-code/) | Boundary rules, import-cycle detection, `check --strict`, and `--baseline` / `--update-baseline` to fail only on new violations | Dead-file / orphan-module report |
| Blast radius of big AI PRs; agents skip full verification | [r/AI_Agents](https://www.reddit.com/r/AI_Agents/comments/1xkbvnu/how_do_you_see_the_blast_radius_of_a_big_ai_pr/), [claude-code #82528](https://github.com/anthropics/claude-code/issues/82528) | Impact, tests to run, risk score, docs-only fast path, `full_suite_recommended`, and local reviewer suggestions (`CODEOWNERS` + Git history) | Optional coverage-aware test prioritization |
| Hosted indexing breaks on monorepos and sends code off-machine | [HN 47260775](https://news.ycombinator.com/item?id=47260775) | Offline, no telemetry, tsconfig paths, and npm/Yarn/pnpm workspace package resolution | Deeper language-specific resolution (AST/compiler-backed option for C#/TS) |

Other known gaps: regex parsing rather than a compiler, no coverage percentage, noisy C# reference edges, and no dead-file report.
