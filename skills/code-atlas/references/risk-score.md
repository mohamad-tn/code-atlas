# Risk score (0–100)

Deterministic score for each changed file in a delta or PR. Formula is fixed; do not invent percentages.

```
score = reach + churn + untested
```

| Component | Range | Definition |
| --- | --- | --- |
| **reach** | 0–50 | Number of non-test reverse dependencies at depth ≤ 3, capped at 50. |
| **churn** | 0–30 | `floor(30 × min(commits_90d, 20) / 20)` where `commits_90d` is non-merge commits touching the file in the last 90 days (`git log --since=90.days.ago`). Outside a git repo: 0. |
| **untested** | 0 or 20 | 20 if no test file reaches this file through the graph (same rule as `impact.untested_targets`); else 0. |

Levels: **low** `< 30`, **medium** `30–59`, **high** `≥ 60`.

## What it is not

- Not a security score, coverage %, or probability of bugs.
- Reach uses static edges only (imports, C# type refs, events). Dynamic links are missed.
- Churn is commit count, not lines changed.

## Example

`format.ts` has 2 reverse dependents, 2 commits in 90 days, and a test reaches it:

`score = 2 + floor(30×2/20) + 0 = 2 + 3 = 5` → **low**.
