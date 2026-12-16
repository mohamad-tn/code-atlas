# Scanner support and limits

Code Atlas reads files with these extensions: `.py`; `.ts`, `.tsx`, `.mts`, `.cts`; `.js`, `.jsx`, `.mjs`, `.cjs`;
`.cs`; `.go`; and `.proto`. It skips symlinks, generated or vendor directories on its ignore list, files over 1 MB,
and files ignored by Git. Other languages are not parsed.

The scanner uses deterministic text patterns. It does not invoke language compilers, package managers, framework
runtime inspection, or language servers. Export condition objects use a fixed static priority, not runtime
environment evaluation. Graph edges are useful navigation hints, not a complete call graph.

| Files | What creates graph edges | Main limits |
| --- | --- | --- |
| JavaScript and TypeScript | Relative `import`, `require()` and literal dynamic `import()` targets. Resolves common file extensions and `index` files. Reads `paths` from the first root `tsconfig.json` or `jsconfig.json` found and uses its first target. Also resolves unique package names declared in npm/Yarn `workspaces` or a simple pnpm `packages:` list. Static `package.json` `exports` root, exact and single-wildcard subpaths are followed to indexed JS/TS files. Without `exports`, root `source`, `module`, `main`, `types` and `typings` entries are tried, then `index`; direct subpaths are also mapped. Tsconfig aliases take precedence. | Does not parse general YAML, follow symlinked packages, guess among duplicate package names, evaluate runtime conditions or resolve nested configs, `extends`, computed imports, or runtime aliases. |
| Python | Textual `import` and `from` statements. Maps relative module paths and tries `.py` or `__init__.py` under the repository root and `src/`. | Does not model `sys.path`, installed packages, namespace packages, dynamic imports, or framework routing. |
| C# | Finds declared class/interface/record/struct/enum names. A file is linked to another file when a token matches a declared type name. | Name matching is not namespace or compiler resolution and can produce false positives or miss aliases and generated types. |
| Go | Links imports inside the root `go.mod` module to Go source files in the matching directory. | Does not resolve external modules, build tags, generated packages, or type-level interface relationships. |
| Protobuf | Links `import` paths that match a scanned `.proto` path at the repository root or relative to the importing file. | Does not follow compiler include paths or generated code in other languages. |

The scanner records function, class, type, and RPC names using line-based patterns. Test-file labels are inferred from
common directory and filename conventions. They are not a test runner and do not measure coverage.

## Framework labels and heuristics

Framework labels are assigned per file from text or imports. They do not confirm that the whole repository uses a
framework, and they do not imply complete framework support.

| Label | Heuristic |
| --- | --- |
| `angular` | A JavaScript or TypeScript file imports a package beginning with `@angular/`. |
| `nextjs` | A JavaScript or TypeScript file imports `next` or `next/*`, or contains a `use client` / `use server` directive. |
| `react` | A JavaScript or TypeScript file imports `react` or `react-dom`, unless an earlier Angular or Next.js rule matched. |
| `node-server` | A JavaScript or TypeScript file imports `express`, `fastify`, `@nestjs/core`, or `@nestjs/common`. |
| `abp` | A C# file contains `Volo.Abp` text or an import with that prefix. |
| `aspnet` | A C# file contains `Microsoft.AspNetCore` text and did not match ABP. |
| `dotnet` | Any other scanned C# file. |
| `python`, `go`, `proto` | Language label only; Django, FastAPI, and other framework routes are not detected. |

Architecture warnings are also heuristic: Next.js client files importing selected server-only package names, Angular
component files mentioning `HttpClient`, and ABP/ASP.NET/.NET `AppService` or `Controller` files with a `DbContext`
field. Read the source before treating a warning as a violation.

Event links use known text patterns: C# `PublishAsync(new Type)` to `IDistributedEventHandler<Type>` or
`ILocalEventHandler<Type>`, plus common MediatR and MassTransit consumer types; JavaScript/TypeScript
`emit`/`publish`/`produce`/`send('name')` to `.on`/`.subscribe`/`.consume('name')`; and a `Topic: "name"` publisher.
Names assembled from variables and runtime routing are not linked.

## Extending a detector

Add the pattern to both `scripts/atlas.py` and `scripts/atlas.mjs`, add a fixture under `tests/fixtures/`, and test
the expected edge and Python/Node parity. Update this file whenever the supported behavior changes.
