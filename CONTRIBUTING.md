# Contributing

Thanks for helping. Small, focused pull requests are easiest to review.

## Setup

You need Python 3.10+, Node.js 18+, Git and Bash. No packages to install.

```bash
python3 -m unittest discover -s tests -v
```

## Rules

- **Two scanners, one behaviour.** Any change to extraction or edges goes into both
  `skills/code-atlas/scripts/atlas.py` and `atlas.mjs`. The parity test fails if their graphs differ.
- **Zero dependencies.** Standard library only, in both runtimes.
- **Add a fixture** under `tests/fixtures/polyglot/` and an assertion for each new rule or stack.
- **Never store source text** (lines, literals, comments) in the graph.
- **Keep `SKILL.md` short** (well under 500 lines); details belong in `references/`.
- **Docs in both languages:** update `README.md` and `README.ar.md` together when behaviour changes.
- Update `CHANGELOG.md` under an `Unreleased` heading.

## Commit messages

[Conventional Commits](https://www.conventionalcommits.org/): `feat:`, `fix:`, `docs:`, `test:`, `chore:`.

## Releasing (maintainers)

Bump `VERSION` in both scanners, `SKILL.md` metadata and `.claude-plugin/*.json`, move the changelog section,
then tag `vX.Y.Z` on `main`. The release workflow publishes the skill zip.
