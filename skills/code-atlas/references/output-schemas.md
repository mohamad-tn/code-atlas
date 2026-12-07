# Output formats (schema 3.0.0)

All paths are repo-relative POSIX paths. Both scanners (`atlas.py`, `atlas.mjs`) write byte-identical JSON
(apart from timestamps). `.code-atlas/` contains a `.gitignore` with `*`, so nothing is committed unless you delete it.

## `.code-atlas/graph.json`

```json
{
  "schema_version": "3.0.0",
  "tool": "code-atlas 1.0.0",
  "updated_at": "2026-12-07T12:00:00Z",
  "stats": {"files": 91, "edges": 164, "reparsed": 2, "added": 0, "modified": 2, "deleted": 0},
  "files": {
    "src/orders/OrderAppService.cs": {
      "sha256": "…", "size": 4210,
      "lang": "csharp", "framework": "abp", "test": false,
      "symbols": [{"name": "OrderAppService", "kind": "class", "line": 12},
                  {"name": "CreateAsync", "kind": "function", "line": 30}],
      "imports": ["Volo.Abp.Application.Services"],
      "publishes": ["OrderCreatedEto"], "consumes": [],
      "namespaces": ["Shop.Orders"], "types": ["OrderAppService"], "words": ["…"],
      "drift": [],
      "churn": 3,
      "notes": {"en": "Creates orders and publishes OrderCreatedEto.", "ar": "ينشئ الطلبات وينشر الحدث OrderCreatedEto."}
    }
  },
  "edges": [{"from": "src/orders/OrderAppService.cs", "to": "src/inventory/StockHandler.cs", "kind": "event", "label": "OrderCreatedEto"}],
  "sessions": [{"at": "2026-12-07T12:00:00Z", "added": [], "modified": ["…"], "deleted": []}]
}
```

- `symbols[].kind`: `function`, `method` (Python), `class`, `type`. No signatures or literals are stored, so secrets in code never reach the atlas.
- `edges[].kind`: `import` (resolved file import: relative JS/TS, `tsconfig` paths, Python modules, Go packages under `go.mod`, proto imports),
  `ref` (C# file uses a type declared in another file), `event` (publisher → consumer by event/topic name).
- `notes` is the only field the agent writes (per language). The scanner preserves it across rescans.
- `words`, `types`, `namespaces` exist only for C# and only to resolve `ref` edges.

## `.code-atlas/delta-pending.json`

`{since, changed[], deleted[], files{path: node}, impact{…}, risk[{file, score, level, impacted, churn_90d, tested}]}`.
`since` is `last-scan` or the git ref passed to `--since`. Risk formula: [`risk-score.md`](risk-score.md).
This is the only file the agent needs to read after a scan.

## `.code-atlas/context-slice.json` (written by `slice <file>`)

`{file, lang, framework, symbols[≤40], depends_on[≤30], used_by[≤30], publishes, consumes, tests[≤20], impacted_count, drift, notes}`.
Typically 200–600 tokens: give it to the agent before it edits that file.
