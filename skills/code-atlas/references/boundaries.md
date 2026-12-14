# Architecture boundary rules

Fail CI when a scanned dependency edge crosses a forbidden layer.

## Config file

Place **`code-atlas.boundaries.json`** at the repository root (or `.code-atlas/boundaries.json`).

```json
{
  "version": 1,
  "rules": [
    {
      "name": "web-must-not-depend-on-api",
      "from": ["web/**"],
      "deny": ["api/**"],
      "kinds": ["import", "ref"]
    }
  ]
}
```

| Field | Meaning |
| --- | --- |
| `name` | Label in reports (required for clarity). |
| `from` | Globs for **source** files (`*`, `?`, `**`). |
| `deny` | Globs for **forbidden targets** of an edge. |
| `kinds` | Edge kinds to enforce. Default: `["import","ref"]`. Add `"event"` only if cross-layer events are also forbidden. |

A violation is any graph edge whose `from` matches a `from` glob and whose `to` matches a `deny` glob.

## Commands

```bash
python3 skills/code-atlas/scripts/atlas.py scan --root .
python3 skills/code-atlas/scripts/atlas.py check --root .          # exit 1 on violations
python3 skills/code-atlas/scripts/atlas.py check --root . --json
python3 skills/code-atlas/scripts/atlas.py check --root . --strict # exit 1 if config missing
```

Same for `atlas.mjs`. The PR Action report lists violations when a config file is present.

## CI

```yaml
- uses: mohamad-tn/code-atlas@053b642a449723f32caf53e75dc9ee49e4b115aa # v1.7.0 (pin a full commit SHA)
  # after scan in the Action, or:
- run: python3 skills/code-atlas/scripts/atlas.py check --root . --strict
```

Or set input `check_boundaries: true` on the Action (see `action.yml`).

## Honest limits

Rules apply only to **detected** edges. Dynamic imports and DI by string are not edges, so they will not fail the check.
