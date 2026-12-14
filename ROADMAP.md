# Roadmap and handoff

Status as of 14 Dec 2026. Latest release: **v1.6.0** (tag `860f006`, CI and Release green). Moving tag `v1` points to the same commit.

## Open pull requests (review and merge order)

| PR | Topic | Notes |
| --- | --- | --- |
| #14 | Snyk W011, W012, W013 fixes | Untrusted-output rules, delta `notice`, label caps, SHA-pinned docs, checksum verification, hook preview unless `--yes` |
| #15 | Action input hardening | `env` instead of `${{ }}` in `run`; escape boundary rule names and drift in PR summaries |
| #16 | README "Why not just ask an AI?" | Docs only, English and Arabic |
| #13 | v1.7.0 monorepo-safe impact | Bumps the version; merge after the others and move their `[Unreleased]` CHANGELOG lines under 1.7.0 |
| #1 | Dependabot: actions/setup-node 7.2.0 | Latest stable; safe to merge |

#14 and #15 both add a CHANGELOG `[Unreleased]` block; the second one merged needs a one-line conflict fix. After v1.7.0 is tagged, update the pinned SHA in README, README.ar, SKILL.md, `references/ci-pr-workflow.yml` and `references/boundaries.md` to the new release commit, then ask skills.sh to re-run the Snyk audit.

## Package decision

Not published yet, on purpose.

- **GitHub Packages (npm)** works with `GITHUB_TOKEN`, but it needs a scoped name (`@mohamad-tn/code-atlas`) and every user must configure registry auth even for public packages. That is worse than the current Git install, so it is not recommended.
- **npm registry (recommended later):** publish `code-atlas` (or `@mohamad-tn/code-atlas`) with npm trusted publishing (OIDC from the Release workflow, `--provenance`). No long-lived secret is stored, but the owner must create the npm package and link this repository once on npmjs.com. Steps: rename the package from `code-atlas-repository` and remove `private`; add `id-token: write` to the release job; run `npm publish --provenance --access public` after the GitHub release.
- **PyPI** would need packaging work (a module layout and entry point); lower value because Node and Python CLIs are at parity and Node is already the global CLI.

## Community pain points and roadmap

Research, Dec 2026. Qualitative signals, not prevalence data. See also `COMMUNITY_RESEARCH.md` in #13.

| Pain point | Sources | Code Atlas today | Next step |
| --- | --- | --- | --- |
| Agents lose context after compaction and re-read the repo, burning tokens | [HN 47260775](https://news.ycombinator.com/item?id=47260775), [r/ClaudeCode](https://www.reddit.com/r/ClaudeCode/comments/1xbq4wv/how_do_developers_using_ai_coding_agents_manage/), [r/ContextEngineering](https://www.reddit.com/r/ContextEngineering/comments/1utge2u/why_ai_tools_fail_on_large_repos_the_stateless/) | `slice`, `delta-pending.json` | Token-budgeted `brief` command, and an MCP server exposing scan, impact and slice |
| Hand-written CLAUDE.md or architecture docs go stale | [HN 47260775](https://news.ycombinator.com/item?id=47260775), [HN 47502032](https://news.ycombinator.com/item?id=47502032) | `render` and the post-commit hook | Generate a short, marked block for AGENTS.md or CLAUDE.md that refreshes on scan |
| Architecture drift from AI suggestions | [r/AI_Agents](https://www.reddit.com/r/AI_Agents/comments/1rbqojq/how_are_you_managing_architectural_drift_from_ai/), [ArchUnit](https://www.archunit.net/blog/fitness-functions-for-ai-generated-code/) | Boundary rules, `check --strict` | Import-cycle detection and a baseline mode that fails only on new violations |
| Blast radius of big AI PRs; agents skip full verification | [r/AI_Agents](https://www.reddit.com/r/AI_Agents/comments/1xkbvnu/how_do_you_see_the_blast_radius_of_a_big_ai_pr/), [claude-code #82528](https://github.com/anthropics/claude-code/issues/82528) | Impact, tests to run, risk score, `full_suite_recommended` (#13) | Suggested reviewers from CODEOWNERS and Git history |
| Hosted indexing breaks on monorepos and sends code off-machine | [HN 47260775](https://news.ycombinator.com/item?id=47260775) | Offline, no telemetry | Workspace package resolution (pnpm, npm, yarn workspaces) beyond tsconfig paths |

Other known gaps: regex parsing rather than a compiler, no coverage percentage, noisy C# reference edges, no dead-file report.
